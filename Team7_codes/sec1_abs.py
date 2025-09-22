import pandas as pd
import requests
import json
import os
import time
import pickle
import argparse
import random

parser = argparse.ArgumentParser(description="none")
parser.add_argument('--year', type=int)
parser.add_argument('--venue', type=str)
parser.add_argument('--cite',type=int)

args = parser.parse_args() 

def paper_extract(id):
    done=False
    count = 0
    while not done:
        try:
            rsp = requests.get(f'https://api.semanticscholar.org/graph/v1/paper/{id}',
                            params={ 'fields':'title,abstract'})
            rsp.raise_for_status()
            result = rsp.json()
            done=True
            time.sleep(3)
        except:
            count += 1
            if count == 10:
                result = None
                done = True
                time.sleep(600)
            time.sleep(10)
    return result, count

random_integer = random.randint(1, 30)
time.sleep(random_integer)
df1=pd.read_csv("paper_db2123.csv")
df2=pd.read_csv("paper_db1820.csv")
df = pd.concat([df1, df2], ignore_index=True)
if args.year != 0:
    df = df[df['year'] == args.year]
df = df[df['conf'] == args.venue]
df = df[df['citationCount'] >= args.cite]

goal = len(df)
with open(f'log/log_{args.year}_{args.venue}_{args.cite}.txt', 'a') as file:
    file.write(f'{goal}\n')

data_for_embedding = []
failed_list = []

fail_count = 0
start = time.time()
start0 = start
total_count = 0
for i, row in df.iterrows():
    total_count += 1
    paper_id = row['paperId']
    result, cnt = paper_extract(paper_id)

    if result is not None:
        result['paper_id'] = result['paperId']
        del result['paperId']
        data_for_embedding.append(result)

    else:
        fail_count+=1
        failed_list.append(paper_id)
    
    if total_count % 1 == 0:
        end = time.time()
        with open(f'log/log_{args.year}_{args.venue}_{args.cite}.txt', 'a') as file:
            avg = (end-start0)/total_count
            remain = avg * (goal-total_count)
            file.write(f'{total_count}_{fail_count}_{cnt}_{end-start}_{remain}\n')
        start = time.time()

        if total_count % 100 == 0:
            with open(f'time/time_{args.year}_{args.venue}_{args.cite}.pkl', 'wb') as f:
                pickle.dump(data_for_embedding, f)

            with open(f'failed/failed_{args.year}_{args.venue}_{args.cite}.pkl', 'wb') as f:
                pickle.dump(failed_list, f)

with open(f'time/time_{args.year}_{args.venue}_{args.cite}.pkl', 'wb') as f:
    pickle.dump(data_for_embedding, f)

with open(f'failed/failed_{args.year}_{args.venue}_{args.cite}.pkl', 'wb') as f:
    pickle.dump(failed_list, f)