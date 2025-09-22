import pickle
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from tqdm import tqdm


KEYWORDS = [
    ["artificial general intelligence", ],

    ["generative ai", ],

    ["ai assistant", ],

    ["synthetic data", ],

    ["machine translation", ],
    ["large language model", ],
    ["chatbot", ],
    ["prompt engineering", ],
    ["retrieval augmented generation", ],

    ["computer vision", ],
    ["autonomous vehicles", ],

    ["foundation model", ],

    ["transfer learning", ],

    ["Internet of Things", ],
    ["edge ai", ],
    ["federated learning", ],

    ["reinforcement learning", ],
    ["decision intelligence", ],

    ["causal ai", ],

    ["ai robot", ],
    ["military ai", ],

    ["ai infrastructure", ],

    ["ai simulation", ],

    ["ai ethics", ],
    ["ai bias", ],

    ["cloud ai", ],

    ["data annotation", ],
]

PERIODS = [
    ['2023-12-01', '2024-05-31'],
    ['2023-06-01', '2023-11-30'],
    ['2022-12-01', '2023-05-31'],
    ['2022-06-01', '2022-11-30'],
    ['2021-12-01', '2022-05-31'],
    ['2021-06-01', '2021-11-30'],
    ['2020-12-01', '2021-05-31'],
    ['2020-06-01', '2020-11-30'],
    ['2019-12-01', '2020-05-31'],
    ['2019-06-01', '2019-11-30'],
]


# Construct langchain
llm = ChatOpenAI(model = "gpt-3.5-turbo", openai_api_key = '...', temperature = 0)

template = """
Identify the sentiment towards the technology '{keyword}' of the news article from -10 to +10 where -10 being the most negative and +10 being the most positve , and 0 being neutral

GIVE ANSWER IN ONLY ONE WORD AND THAT SHOULD BE THE SCORE

Title of article : {title}
Description of article : {description}
"""

prompt = PromptTemplate(template = template, input_variables = ["keyword", "title", "description"])

llm_chain = LLMChain(prompt = prompt, llm = llm)

with open('collected_news.pickle', 'rb') as f:
    collected_news = pickle.load(f)


# sentiment analysis
for keyword in tqdm(KEYWORDS):
    keyword = keyword[0]
    for j, period in enumerate(PERIODS):
        if 'sentiments' in collected_news[keyword][j].keys():
            continue
        else:
            titles = collected_news[keyword][j]['title']
            descriptions = collected_news[keyword][j]['description']
            assert len(titles) == len(descriptions)
            sentiments = []
            for title, desc in zip(titles, descriptions):
                params = {"keyword":keyword, "title":title, "description": desc}
                sentiments.append(llm_chain.run(**params))
            assert len(sentiments) == len(titles)
            collected_news[keyword][j]['sentiments'] = sentiments


# save
with open('news_with_sentiments.pickle', 'wb') as f:
    pickle.dump(collected_news, f)