import os

EXPIRE_TIME = int(os.getenv("EXPIRE_TIME", 1))

ZH_QUESTION=(f"请阅读以下小说\n"
                f"---小说正文开始----\n"
                f"###novel###\n"
                f"---小说正文结束----\n"
                f"现在回答问题：###question###\n"
                f"你的选项为###candidate_answer###\n"
                f"直接给出正确选项，不要回答其他内容。不能回答不存在的选项。"
                )

EN_QUESTION=(f"Please read the following novel:\n"
f"---Beginning of the novel---\n"
f"###novel###\n"
f"---End of the novel---\n"
f"Now answer the question: ###question###\n"
f"Your options are: ###candidate_answer###\n"
f"Directly provide the correct option without adding any other content. Do not answer with non-existent options."
)

# -------------generator setup-------------
# For oepnai api and ollam, you only need one
# Openai setup
BASE_URL = os.getenv("OPENAI_BASE_URL", "")
API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL_NAME="qwen3-max-2026-01-23"

# Ollama setup
OLLAMA_MODEL_NAME = "qwen3.5:27b"  # Can be changed as needed, ensure it has been downloaded via ollama pull

LANGUAGE = "en"        # Language, now support: zh (Chinese) en (English)

# Novel generation configuration
NOVEL_EPOCHS = 100                  # Number of cycles
NOVEL_LENGTH = 10000          # Target word count per novel

# Sentence generation configuration
SENTENCES_EPOCHS = 1000            # Number of sentences to generate 

# Candidate pool for randomly generating raw_info (can be expanded as needed)
import json
with open('db/zh/candidate.json', 'r') as f:
    zh_candidate = json.load(f)

ZH_WHO_LIST=zh_candidate['ZH_WHO_LIST']
ZH_WHAT_LIST=zh_candidate['ZH_WHAT_LIST']
ZH_WHERE_LIST=zh_candidate['ZH_WHERE_LIST']
ZH_NOVEL_PROMPT=f"请用中文生成一篇小说，字数大约在{NOVEL_LENGTH}字左右。小说内容应当连贯，有基本情节。只输出小说正文，不要添加任何解释或说明。"
ZH_SENTENCE_PRROMPT=(f"请用中文生成一句话,字数在10到100字。"
f"要求包含以下元素：人物：###who###，地点：###where###，事件：###what###。"
f"要求不得出现###who###，###where###，###what###，但是可以清晰的分析出人物、地点、事件。"
f"只输出这句话本身，不要任何额外内容。")

with open('db/en/candidate.json', 'r') as f:
    en_candidate = json.load(f)

EN_WHO_LIST=en_candidate['EN_WHO_LIST']
EN_WHAT_LIST=en_candidate['EN_WHAT_LIST']
EN_WHERE_LIST=en_candidate['EN_WHERE_LIST']
EN_NOVEL_PROMPT=f"Please write a novel in English, approximately {NOVEL_LENGTH} words in length. The novel should have a coherent plot and basic storyline. Output only the novel text, without adding any explanations or descriptions."
EN_SENTENCE_PRROMPT=(f"Please generate a sentence in English, with a word count between 10 and 100 words."
f"The sentence must include the following elements: Character: ###who###, Location: ###where###, Event: ###what###."
f"###who###, ###where###, and ###what### must not appear in the sentence, but the character, location, and event should be clearly identifiable."
f"Output only the sentence itself, without any additional content.")




