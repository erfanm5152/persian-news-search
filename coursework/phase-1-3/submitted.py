import json
from hazm import *
import string
import pickle
import re


# pre-process & tokenizer & linguistic modules
# pre-process


def pre_process(content, for_show=False):
    normalizer = Normalizer(token_based=True)
    result = normalizer.normalize(content)
    if not for_show:  # baraye namayesh niazi nist ke alaem hazf shavand
        result = result.translate(str.maketrans('', '', string.punctuation + "؟×،«»؛"))
    return result


# tokenizer & linguistic modules
def stemming(term, lemmatizer=Lemmatizer()):
    return lemmatizer.lemmatize(term)  # estefade az stemmer ???


def check_stop_words(term):
    return term in utils.stopwords_list()[:10]


def tokenized_document(doc_id, document_content):
    position = 1  # baraye sakhte shaakes makani
    result = []
    lemmatizer = Lemmatizer()
    temp = pre_process(document_content)
    for term in word_tokenize(temp):
        if not check_stop_words(term):
            result.append([stemming(term, lemmatizer), doc_id, position])  # 0 = word , 1= docid , 2= position
            position += 1  # ezafe kardan position
    return result[:-2]


def tokenizer(collection):
    result = []
    for i in range(len(collection)):
        result += tokenized_document(i, collection[f'{i}']['content'])
    return result


# indexer
# indexer 1 use dictionary for postings

def indexer1(all_tokens):
    index = {}
    for token in all_tokens:
        term, doc_id, position = token
        if term not in index.keys():
            index[term] = {}
            index[term]['doc.freq'] = 0
            index[term]['postings'] = {}
        if doc_id not in index[term]['postings'].keys():
            index[term]['doc.freq'] += 1
            index[term]['postings'][doc_id] = [0, []]
        index[term]['postings'][doc_id][0] += 1  # in document freq
        index[term]['postings'][doc_id][1].append(position)
    return index


# indexer 2 use list for postings

# ravesh2
# kond tar az ravesh1

def get_doc_ids(postings_list):
    doc_ids = set()
    for posting in postings_list:
        doc_ids.add(posting['doc_id'])
    return doc_ids


def indexer2(all_tokens):
    index = {}
    for token in all_tokens:
        term, doc_id, position = token
        if term not in index.keys():
            index[term] = {}
            index[term]['doc.freq'] = 0
            index[term]['postings'] = []
        if doc_id not in get_doc_ids(index[term]['postings']):
            index[term]['doc.freq'] += 1
            index[term]['postings'].append({'doc_id': doc_id, 'in_doc.freq': 0, 'positions': []})
        index[term]['postings'][-1]['in_doc.freq'] += 1  # in document freq
        index[term]['postings'][-1]['positions'].append(position)
    return index


###################################################################################################
# load dataset
file = open('IR_data_news_12k.json', 'r')
collection = json.load(file)

# file.close()

all_tokens = []

# baraye ejraye saritar
# 1- temp = {}
# for i in range(1000):
#     temp[f'{i}'] = collection[f'{i}']
# all_tokens = tokenizer(temp)
# 2-
with open('tokens.pkl', 'rb') as file:
    all_tokens = pickle.load(file)

# 3- all_tokens = tokenizer(collection)

# sort token stream based on term
all_tokens.sort(key=lambda x: x[0])  # sort bar asase term # * index1 niazi be moratab sazi nadarad

index1 = indexer1(all_tokens)


# index2 = indexer2(all_tokens)
####################################################################################################

# query processing
# merge
# bedone estefade az ravesh slide
def intersect(*args, index=index1, previous_result=None):  # vorodi kalamat ast

    answer = set(index[args[0]]['postings'])
    for term in args:
        answer = answer & set(index[term]['postings'])  # ba estefade az amal gar eshterak
    if previous_result is not None:
        answer = answer & set(previous_result)
    return sorted(answer)


# ba estefade az ravesh slide
def merge(*args, index=index1):
    answer = []
    postings = [list(index[term]['postings'].keys()) for term in args]
    p = [0 for _ in range(len(args))]  # baraye har term yek pointer dar nazar migirim
    while all(map(lambda x, i: x < len(postings[i]), p,
                  range(len(args)))):  # ta zamani ke hame pointer az tol liste shan kochek tar hastand edame darad

        if len(set(map(lambda x, i: postings[i][x], p,
                       range(len(args))))) == 1:  # agar hame pointer ha dar list ha be yek docID ehsare dashtand
            answer.append(postings[0][p[0]])
            p = list(map(lambda x: x + 1, p))  # ezafe kardan hame pointer ha
        else:
            temp = list(map(lambda x, i: postings[i][x], p,
                            range(len(args))))  # peyda kardan meghdar be ezae har pointer dar har list
            min_index = temp.index(min(temp))  # peyda kardan minimum
            p[min_index] += 1  # ezafe kardan +1 be meghdar pointeri ke roye minimum ast

    return answer


# phrase
def phrase_search(phrase, index=index1, previous_result=None):  # vorodi ebarat ast
    answer = []
    terms = word_tokenize(pre_process(phrase))
    for term in terms:
        if check_stop_words(term):
            terms.remove(term)
    terms = list(map(stemming, terms))  # ta inja marbot be tokenize kardan ebarat ast
    joint_documents = intersect(
        *terms)  # doc_id haye moshtarak ra peyda mikonad. (*terms baraye estefade az list be jaye *args estefade mishavad)
    # joint_documents = merge(*terms) ba estefade az ravesh slide
    for doc_id in joint_documents:
        for position in index[terms[0]]['postings'][doc_id][1]:  # check kardane position ha
            flag = True
            for i in range(1, len(terms)):
                if position + i not in index[terms[i]]['postings'][doc_id][1]:
                    flag = False
                    break
                if i == len(terms) - 1 and flag:
                    break
            if flag:
                answer.append(doc_id)
                break
    if previous_result is not None:
        answer = sorted(set(answer) & set(previous_result))
    return answer


# not
def and_not(term2, term1=None, index=index1, previous_result=None):
    if term1 is None:  # estefade az - roye set ha
        return sorted(set(previous_result) - set(index[term2]['postings']))
    else:  # ravesh slide
        answer = []
        postings1 = list(index[term1]["postings"].keys())
        postings2 = list(index[term2]["postings"].keys())
        p1 = 0
        p2 = 0
        while p1 < len(postings1):
            if postings1[p1] == postings2[p2]:
                p1 += 1
                p2 += 1
            else:
                if postings1[p1] < postings2[p2]:
                    answer.append(postings1[p1])
                    p1 += 1
                else:
                    p2 += 1
        return answer


# OR
def OR(previous_result, *args, index=index1):
    result = set()
    for term in args:  # ba estefade az | (union) roye postings.
        result = result | set(index[term]['postings'].keys())

    result = result - set(previous_result)
    return sorted(result)


# get phrase
def get_phrase(text):  # beyne "" ra bar migardanad
    return re.findall(r'"(.*?)"', text)


def ranking(result, *args, index=index1):  # bar asase majomoe tedad tekrare kalamat "and" dar query
    if len(result) and len(args) == 0:
        return []

    ranks = {}
    for doc_id in result:
        counter = 0
        for term in args:
            counter += index[term]['postings'][doc_id][0]

        ranks[doc_id] = counter

    result.sort(key=lambda x: ranks[x], reverse=True)

    return result


def query_processor(query):  # bedast avardane bakhsh haye mokhtalef query
    result = {}

    result['and'] = [term for term in word_tokenize(pre_process(query))]

    if '"' in query:
        result['phrase'] = get_phrase(query)[0]
        for term in word_tokenize(pre_process(result['phrase'])):
            if term in result['and']:
                result['and'].remove(term)
    if '!' in query:
        result['not'] = pre_process(query.split('!')[1].strip().split(' ')[0].strip())
        result['and'].remove(result['not'])
        result['not'] = stemming(result['not'])

    for i in range(len(result['and'])):
        result['and'][i] = stemming(result['and'][i])

    return result


def query_process(query):  # search query pardazesh shode
    answer = []
    query = query_processor(query)

    if query['and']:
        answer = intersect(*query['and'])
        # answer = merge(*query['and'])
    if 'phrase' in query.keys():
        if answer:
            answer = phrase_search(query['phrase'], previous_result=answer)
        else:
            answer = phrase_search(query['phrase'])
    if 'not' in query.keys():
        answer = and_not(query['not'], previous_result=answer)

    # ranking
    if query['and']:
        answer = ranking(answer, *query['and'])  # bar asase kalamat "and" anjam mishvad

    if 'not' not in query.keys() and 'phrase' not in query.keys():  # dar sorati az OR estefade mishvad ke not va phrase ra nadashte bashim
        answer += OR(answer, *query['and'])
    return answer


def check_phrase(sentence_words, phrase_words, contain_phrase):  # check mikonad ke phrase dar jomle amade ya na
    if not contain_phrase:
        return False
    if len(sentence_words & phrase_words) == len(phrase_words):
        return True
    return False


def show_result(result, query, collection=collection):
    temp = result
    phrase_words = set()
    contain_phrase = False
    if 'phrase' in query.keys():
        contain_phrase = True
        phrase = pre_process(query['phrase'])
        phrase_words = set(map(stemming, word_tokenize(phrase))) - set(
            utils.stopwords_list()[:10])  # kalamat phrase ra be dast miavarad
    if len(temp) > 5:
        temp = temp[:5]
    for doc_id in temp:
        print(f'TITLE: {collection[str(doc_id)]["title"]}')
        print(f'LINK: {collection[str(doc_id)]["url"]}')
        print(f'DOC_ID: {doc_id}')
        print('SENTENCES: ')
        for sentence in sent_tokenize(collection[str(doc_id)]["content"]):
            sentence = pre_process(sentence, for_show=True)
            sentence_words = set(map(stemming, word_tokenize(sentence)))
            if set(query['and']) & sentence_words or check_phrase(sentence_words, phrase_words, contain_phrase):
                print('\t' + sentence)
        print('______________________________________________________________________________')
    print('^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^')


########################################################################################################################
while True:
    query_free_text = input()
    if query_free_text == 'exit':
        break
    show_result(result=query_process(query_free_text), query=query_processor(query_free_text))
