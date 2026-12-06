"""Recreate synthetic E1 observations; no real participant data."""
import csv
import random
from pathlib import Path

rng = random.Random(20261207)
types = ['졸업 예정 취업 준비','졸업 후 취업 준비','이직 준비','비전공 취업 준비','전공 미지정 취업 준비']
yesnotes = ['가상 반응: 일정이 한곳에 있어 계획에 옮겼다.','가상 반응: 날짜를 구체적 할 일로 정리했다.','가상 반응: 원문 링크가 있어 확인 후 기록했다.']
nonotes = ['가상 반응: 기존 일정표가 있어 옮길 필요를 못 느꼈다.','가상 반응: 목표 시험이 확정되지 않아 기록을 미뤘다.','가상 반응: 수동으로 다시 적는 과정이 번거로웠다.']
generated = []
for i in range(10):
    success = rng.random() < 0.5
    hours = rng.randint(1, 168) if success else ''
    kind = rng.choice(['캘린더','메모','할 일 목록']) if success else ''
    note = rng.choice(yesnotes if success else nonotes)
    generated.append([f'V{i+1:02}', types[i % len(types)], '가상 제공', '예' if success else '아니오', kind, str(hours), note])
with (Path(__file__).parent/'synthetic-responses.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.reader(f))[1:]
if rows != generated:
    raise SystemExit('Stored synthetic data do not match the stated generation procedure.')
print('Synthetic data reproducible; M1 =',sum(row[3] == '예' for row in rows),'/',len(rows))
