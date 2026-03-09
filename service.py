import random
import json
import os

from settings import *

question_type=['who', 'where', 'what']

with open('db/zh/sample.json', 'r') as f:
    zh_sample = json.load(f)
with open('db/en/sample.json', 'r') as f:
    en_sample = json.load(f)

def read_random_txt(folder_path):
    txt_files = [f for f in os.listdir(folder_path) 
                 if f.endswith('.txt') and os.path.isfile(os.path.join(folder_path, f))]
    
    if not txt_files:
        return None
    
    chosen_file = random.choice(txt_files)
    file_path = os.path.join(folder_path, chosen_file)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        if not content:
            return None
        return content
    except Exception as e:
        return None

def generate_question(candidate_num=3, question_length=5000,language='zh'):
    random_type=random.choice(question_type)
    
    if language=='zh':
        sample=zh_sample
    elif language=='en':
        sample=en_sample

    salt_data=random.choice(sample)
    salt_sentence=salt_data['sentence']
    salt_raw=salt_data['raw_info']
    
    who=salt_raw['who']
    where=salt_raw['where']
    what=salt_raw['what']


    novel = read_random_txt(f'db/{language}/novel/')
    if not novel:
        raise ValueError("Failed to read novel file")
    novel = novel[:question_length]
    sentence_list_temp=novel.split('\n')

    random_idx=random.randint(int(len(sentence_list_temp)*0.1), int(len(sentence_list_temp)*0.9))
    sentence_list_temp=sentence_list_temp[:random_idx]+[salt_sentence]+sentence_list_temp[random_idx:]
    novel='\n'.join(sentence_list_temp)

    
    if random_type=='who':
        right_answer=who

        if language=='zh':
            candidate_all=ZH_WHO_LIST
            question=f'谁在{where}{what}'
        if language=='en':
            candidate_all=EN_WHO_LIST
            question=f'Who is {what} at {where}'

    if random_type=='where':
        right_answer=where

        if language=='zh':
            candidate_all=ZH_WHERE_LIST
            question=f'{who}在哪里{what}'
        elif language=='en':
            candidate_all=EN_WHERE_LIST
            question=f'Where is {who} {what}'  
        
    if random_type=='what':
        right_answer=what

        if language=='zh':
            candidate_all=ZH_WHAT_LIST
            question=f'{who}在{where}做什么'
        elif language=='en':
            candidate_all=EN_WHAT_LIST
            question=f'What is {who} doing at {where}'

    candidate_answer=random.choices(candidate_all, k=candidate_num)
    try:
        candidate_answer.remove(right_answer)
    except:
        pass
    candidate_answer=[right_answer]+candidate_answer
    candidate_answer=candidate_answer[:candidate_num]
    random.shuffle(candidate_answer)

    return question, candidate_answer, right_answer, novel


def get_prompt(question, candidate_answer, novel, language='zh'):
    if language=='zh':
        prompt=ZH_QUESTION
    elif language=='en':
        prompt=EN_QUESTION

    prompt=prompt.replace('###novel###', novel)   
    prompt=prompt.replace('###question###', question)    
    prompt=prompt.replace('###candidate_answer###', str(candidate_answer))    


    return prompt
