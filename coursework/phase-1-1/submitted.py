import json

file = open('IR_data_news_12k.json', 'r')
collection = json.load(file)

from hazm import *
import string


def pre_process(content):
    normalizer = Normalizer(token_based=True)
    result = normalizer.normalize(content)
    result = result.translate(str.maketrans('', '', string.punctuation + "؟×،«»؛"))
    return result


def stemming(term, lemmatizer):
    return lemmatizer.lemmatize(term)


def check_stop_words(term):
    return term in utils.stopwords_list()[:10]


all_tokens = []


def tokenized_document(doc_id, document_content):
    result = []
    lemmatizer = Lemmatizer()
    temp = pre_process(document_content)
    for term in word_tokenize(temp):
        if not check_stop_words(term):
            result.append([stemming(term, lemmatizer), doc_id])
    return result[:-2]


def tokenizer(collection):
    result = []
    for i in range(len(collection)):
        result += tokenized_document(i, collection[f'{i}']['content'])
    return result


all_tokens = tokenizer(collection)
