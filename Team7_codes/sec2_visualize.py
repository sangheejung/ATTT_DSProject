import pickle
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import SplineTransformer
from sklearn.pipeline import make_pipeline
import matplotlib.pyplot as plt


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

# load & preprocess the trend data

# load
with open('trend_dfs.pickle', 'rb') as f:
    trend_dfs = pickle.load(f)

del trend_dfs['IoT']

# join dataframes
for k, v in trend_dfs.items():
    try:
        trend_dfs[k] = trend_dfs[k].drop(columns="isPartial")
    except KeyError:
        pass

merged_trend = pd.concat(trend_dfs.values(), axis=1)

# moving average
sma_trend = merged_trend.rolling(12).mean()[11:]


# linear spline regression
def compress_floats(float_list, tolerance=1e-6):
    if len(float_list) == 0:
        return []

    compressed_list = []
    current_segment = [float_list[0]]

    for i in range(1, len(float_list)):
        if abs(float_list[i] - current_segment[-1]) > tolerance:
            # 평균값을 계산하고 현재 구간을 초기화
            average = sum(current_segment) / len(current_segment)
            compressed_list.append(average)
            current_segment = [float_list[i]]
        else:
            current_segment.append(float_list[i])

    # 마지막 구간의 평균값을 추가
    if current_segment:
        average = sum(current_segment) / len(current_segment)
        compressed_list.append(average)

    return compressed_list

trend_lines = {k[0]:None for k in KEYWORDS}

df = sma_trend

# 매듭점(distinct regions + 1)의 개수
max_knots = 11

# 각 컬럼에 대해 1차 스플라인 회귀를 수행
for column in df.columns:
    regression_result = dict()

    x = np.arange(len(df)).reshape(-1, 1)
    y = df[column].values

    # 스플라인 변환기와 선형 회귀 모델을 포함하는 파이프라인 생성
    spline = SplineTransformer(n_knots=max_knots, degree=1, include_bias=False)
    model = make_pipeline(spline, LinearRegression())

    # 모델 학습
    model.fit(x, y)

    # 예측 값 생성 및 저장
    y_spline = model.predict(x)
    regression_result['y_spline'] = y_spline

    # 각 구간의 기울기 계산 및 저장
    slopes = np.diff(y_spline)
    regression_result['slopes'] = compress_floats(slopes)
    assert len(regression_result['slopes']) == 10

    # 절댓값이 0.1보다 큰 값이 처음 나오는 인덱스 찾기
    start_index = next((i for i, slope in enumerate(slopes) if abs(slope) > 0.1), None)
    start_period_idx = next((i for i, slope in enumerate(regression_result['slopes']) if abs(slope) > 0.1), None)
    regression_result['start_index'] = start_index
    regression_result['valid_periods'] = PERIODS[start_period_idx:]

    # 전체결과 기록
    trend_lines[column] = regression_result

# trend_lines[{keyword}] =
#     {'y_spline':[], 'slopes':[], 'start_index':int, 'valid_periods':[]}


# load sentiment analysis

# load
with open('news_with_sentiments.pickle', 'rb') as f:
    news_with_sentiments = pickle.load(f)

# preprocess
sentiments_lists = dict()

for keyword, period_data in news_with_sentiments.items():
    sentiments_list = []
    for period_idx, data in sorted(period_data.items()):
        sent_by_per = [1 if int(s) > 0 else -1 if int(s) < 0 else 0 for s in data['sentiments']]
        sentiments_list.append(sent_by_per)
    sentiments_lists[keyword] = sentiments_list[::-1]

avg_sentiments = dict()

for keyword, sentiments_list in sentiments_lists.items():
    avg_sents = []
    for sent_list in sentiments_list:
        if len(sent_list) > 0:
            avg_sents.append((len(sent_list), np.average(sent_list)))
        else:
            avg_sents.append((0, 0))
    avg_sentiments[keyword] = avg_sents


# plot
def plot_search_volume_and_sentiment(x, y, y_spline, sentiment, start_index: int, title: str):
    """
    x: 시간축 정보 리스트
    y_spline: 최근 5개년치 구글 검색량 데이터 리스트
    sentiment: 최근 5년을 6개월 단위로 나눈 각 구간에 대한 평균치 데이터 리스트
    """
    # 6개월 단위로 나눈 시점 설정 (x의 데이터 범위에 맞춰 조정)
    fig, ax1 = plt.subplots()

    # 가로축 설정
    ax1.set_xlabel('Date')

    # 왼쪽 y축 설정
    ax1.set_ylabel('trend', color='tab:blue')
    ax1.plot(x, y, color='tab:blue', label='trend')
    ax1.plot(x, y_spline, color='skyblue', label='regression')
    ax1.tick_params(axis='y', labelcolor='tab:blue')

    # 오른쪽 y축 설정
    ax2 = ax1.twinx()
    ax2.set_ylabel('sentiment', color='tab:red')
    ax2.set_ylim(-1.1, 1.1)
    ax2.scatter(x[start_index:], sentiment[start_index:], color='tab:red', label='sentiment', s=3)
    ax2.tick_params(axis='y', labelcolor='tab:red')

    # 제목 및 범례 추가
    fig.suptitle(title)
    fig.tight_layout()  # 그래프 간격 자동 조절
    ax1.legend(loc='lower left')
    ax2.legend(loc='lower right')

    plt.show()

def multiply_intervals(arr1, arr2):
    interval_size = len(arr1) // len(arr2)
    result = np.ones_like(arr1)
    for i in range(len(arr2)):
        start_idx = i * interval_size
        end_idx = start_idx + interval_size
        result[start_idx:end_idx] = arr2[i]

    # 남은 구간 처리 (만약 l1이 l2 * interval_size보다 큰 경우)
    if len(arr1) % len(arr2) != 0:
        remaining_start_idx = len(arr2) * interval_size
        result[remaining_start_idx:] = arr2[-1]

    return result

for keyword in KEYWORDS:
    keyword, stage = keyword
    x = sma_trend.index
    y = sma_trend[keyword].values
    y_spline = trend_lines[keyword]['y_spline']
    start_index = trend_lines[keyword]['start_index']
    sentiment = avg_sentiments[keyword]
    # sentiment = [ele[1] - (10-ele[0])/20 for ele in sentiment]
    sentiment = [ele[1] for ele in sentiment]
    sentiment = multiply_intervals(y_spline, sentiment)
    plot_search_volume_and_sentiment(x, y, y_spline, sentiment, start_index, f"{keyword} ({stage})")