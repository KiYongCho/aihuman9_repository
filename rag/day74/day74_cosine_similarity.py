# day74_cosine_similarity.py
# 코사인 유사도(Cosine Similarity)

import numpy as np
from util.print_util import pp, up

# 비교할 두 개의 벡터 정의
a = np.array([1, 2])
b = np.array([2, 3])

# 두 벡터의 내적 계산
dot_product = np.dot(a, b) # 1*2 + 2*3 = 8

# 각 벡터의 크기 계산
norm_a = np.linalg.norm(a) # 벡터 a의 크기 = sqrt(1^2 + 2^2) = sqrt(5) = 2.23...
norm_b = np.linalg.norm(b) # 벡터 b의 크기 = sqrt(2^2 + 3^2) = sqrt(13) = 3.60...

# 코사인 유사도 계산
similarity = dot_product / (norm_a * norm_b) # 8 / (2.23 * 3.60) = 0.997

# 부동소수점 계산 오차 방지
similarity = np.clip(similarity, -1.0, 1.0)

# 두 벡터 사이의 각도 계산
# 라디언 = arccos(코사인유사도)
# np.degrees() : 라디언 > 도 변환
angle = np.degrees(np.arccos(similarity))

# 유클리드 거리 계산
distance = np.linalg.norm(a - b) # sqrt((1-2)^2 + (2-3)^2) = sqrt(2) = 1.41...

# 결과 출력
pp(f"벡터 a: {a}")
pp(f"벡터 b: {b}")
pp(f"내적: {dot_product}")
pp(f"벡터 a의 크기: {norm_a}")
pp(f"벡터 b의 크기: {norm_b}")
pp(f"코사인 유사도: {similarity:.4f}")
pp(f"각도: {angle:.2f}도")
pp(f"유클리드 거리: {distance:.4f}")

up(5)













