import json
from hazm import *
import string
import pickle


def pre_process(content):
    normalizer = Normalizer(token_based=True)
    result = normalizer.normalize(content)
    result = result.translate(str.maketrans('', '', string.punctuation + "؟×،«»؛"))
    return result


def stemming(term, lemmatizer):
    return lemmatizer.lemmatize(term)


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
    print(doc_id)
    return result[:-2]


def tokenizer(collection):
    result = []
    for i in range(len(collection)):
        result += tokenized_document(i, collection[f'{i}']['content'])
    return result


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


file = open('IR_data_news_12k.json', 'r')
collection = json.load(file)
file.close()

all_tokens = tokenizer(collection)

# baraye zakhire kardan token ha
#
# with open('tokens.pkl', 'wb') as file:
#     pickle.dump(all_tokens, file)
# ---------------------------------------------------
# baraye load kardan token ha
# with open('tokens.pkl','rb') as file:
#     all_tokens = pickle.load(file)

all_tokens.sort(key=lambda x: x[0])  # sort bar asase term # baraye indexer2

index1 = indexer1(all_tokens)

index2 = indexer2(all_tokens)
