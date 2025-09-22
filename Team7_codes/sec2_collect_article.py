import requests
import time
import pickle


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

API_KEYS = [
    '...',
    '...',
    '...',
]

def get_news(keyword: str, dur: list[str], num: int, apikey: str):   # 100 requests per day
    r = requests.get(
    'https://gnews.io/api/v4/search',
    params={'q': keyword,'from':dur[0]+'T00:00:00Z','to':dur[1]+'T23:59:59Z', 'in':'title,description,content',
            'sortby':'relevance','apikey':apikey}
    )
    r.raise_for_status()
    rel=r.json()
    art={'title':[],'publishedAt':[],'source':[],'url':[],'description':[]}
    for i in range(min(len(rel['articles']),num)):
        for k in art.keys():
            if k=='publishedAt':
                art[k].append(rel['articles'][i][k][:10])

            elif k=='source':
                art[k].append(rel['articles'][i][k]["name"])

            else:
                art[k].append(rel['articles'][i][k])

    return art


# call API
news = dict()

for keyword in KEYWORDS:
    keyword = keyword[0]
    news[keyword] = {j:None for j in range(len(PERIODS))}

api_key_calls = dict()

for i, keyword in enumerate(KEYWORDS):
    keyword = keyword[0]
    api_key = API_KEYS[i//10]
    for j, dur in enumerate(PERIODS):
        if news[keyword][j] is None:
            news[keyword][j] = get_news(keyword, dur, 10, api_key)

        try:
            api_key_calls[api_key] += 1
        except KeyError:
            api_key_calls[api_key] = 1

        time.sleep(1)


# save
with open('collected_news.pickle', 'wb') as f:
    pickle.dump(news, f)
