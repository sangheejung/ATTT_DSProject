import os
import pickle
import time
from pytrends.request import TrendReq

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

pytrend = TrendReq()

# call API or load saved data
if 'trend_dfs.pickle' in os.listdir():
    with open('trend_dfs.pickle', 'rb') as f:
        trend_dfs = pickle.load(f)
else:
    trend_dfs = dict()

    for (k,) in KEYWORDS:
        while True:
            try:
                pytrend.build_payload(kw_list=[k], timeframe='today 5-y')
                trend_dfs[k] = pytrend.interest_over_time()
                print(f"Succeed : {k}")
                break
            except Exception as e:
                print(f"Fail & retry : {k} - ", e)
            finally:
                time.sleep(5)

                
# validate data
for k, df in trend_dfs.items():
    assert len(df) > 100, f"something wrong : {k}"

index_date = None
for k, df in trend_dfs.items():
    if index_date is None:
        index_date = df.index
    else:
        assert index_date.equals(df.index)


# save
if 'trend_dfs.pickle' not in os.listdir():
    with open('trend_dfs.pickle', 'wb') as f:
        pickle.dump(trend_dfs, f)
