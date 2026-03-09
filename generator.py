
import os
import random
import json
from typing import Dict
from settings import *
from llm import call_ollama, batch_call_api

def ensure_dir(directory: str) -> None:
    if not os.path.exists(directory):
        os.makedirs(directory)

def run_novel_task(language, mode):
    if language=='zh':
        prompt = ZH_NOVEL_PROMPT
    elif language=='en':
        prompt = EN_NOVEL_PROMPT
    else:
        raise NotImplementedError(f"Language '{language}' not supported")

    output_dir=f"db/{language}/novel"
    ensure_dir(output_dir)

    print(f"Start generating {NOVEL_EPOCHS} novels, each approximately {NOVEL_LENGTH} words, saved to the {output_dir}/ directory")
    
    if mode=='ollama':
        for epoch in range(1, NOVEL_EPOCHS + 1):
            print(f"Generating novel {epoch}...")
            novel = call_ollama(prompt)

            if novel:
                file_path = os.path.join(output_dir, f"{epoch}.txt")
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(novel)
                print(f"Novel {epoch} has been saved to {file_path}")
            else:
                print(f"Failed to generate novel {epoch}")
    
    elif mode=='openai':
        results=batch_call_api([prompt for i in range(NOVEL_EPOCHS)])
        for i in range(NOVEL_EPOCHS):
            novel=results[i]
            if novel:
                file_path = os.path.join(output_dir, f"{i+1}.txt")
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(novel)
                print(f"Novel {i+1} has been saved to {file_path}")
            else:
                print(f"Failed to generate novel {i+1}") 
    else:
        print('Unsupported mode!')



def generate_raw_info(language) -> Dict[str, str]:
    """Get random raw_info dict"""
    if language=='zh':
        return {
        "who": random.choice(ZH_WHO_LIST),
        "where": random.choice(ZH_WHERE_LIST),
        "what": random.choice(ZH_WHAT_LIST)
    }

    if language=='en':
        return {
            "who": random.choice(EN_WHO_LIST),
            "where": random.choice(EN_WHERE_LIST),
            "what": random.choice(EN_WHAT_LIST)
        }
    
    raise NotImplementedError(f"Language '{language}' not supported")


def run_sentence_task(language, mode):
    output_dir=f"db/{language}/"
    ensure_dir(output_dir)

    output_path=f"db/{language}/sample.json"  # Sentence save file
    
    print(f"Start generating {SENTENCES_EPOCHS} sentences, save to {output_path}")
    
    prompt_list=[]
    raw_info_list=[]
    for i in range(SENTENCES_EPOCHS):
        if language=='zh':
            prompt = ZH_SENTENCE_PRROMPT
        elif language=='en':
            prompt = EN_SENTENCE_PRROMPT
        else:
            raise NotImplementedError(f"Language '{language}' not supported")

        raw_info = generate_raw_info(language)

        prompt=prompt.replace('###who###', raw_info['who'])
        prompt = prompt.replace('###where###', raw_info['where'])
        prompt = prompt.replace('###what###', raw_info['what'])
        prompt_list.append(prompt)
        raw_info_list.append(raw_info)

    json_data=[]

    if mode=='ollama':
        for i in range(SENTENCES_EPOCHS):
            print(f"Generating sentence {i}...")            
            sentence = call_ollama(prompt_list[i])
            
            if sentence:
                json_data.append({'raw_info': raw_info_list[i], 'sentence': sentence})
            else:
                print(f"Failed to generate sentence {i}")
    
    elif mode=='openai':
        results=batch_call_api(prompt_list)
        for i in range(SENTENCES_EPOCHS):
            sentence=results[i]
            if sentence:
                json_data.append({'raw_info': raw_info_list[i], 'sentence': sentence})
            else:
                print(f"Failed to generate sentence {i}")
    else:
        print('Unsupported mode!')
    
    with open(output_path, "w", encoding="utf8") as file:
        json.dump(json_data, file, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    print("===== Starting the novel generation task =====")

    # mode: ollama/openai
    run_novel_task(LANGUAGE, mode='ollama')


    print("\n===== Starting the sentence generation task =====")
    
    # mode: ollama/openai
    run_sentence_task(LANGUAGE, mode='ollama')

    print("\nAll tasks completed!")

