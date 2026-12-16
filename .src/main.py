import numpy as np
import pandas as pd
from pathlib import Path


# 各分数段对应绩点（包含下限）
PERCENTAGE = np.array([0, 60, 64, 68, 72, 75, 78, 82, 85, 90], dtype=float)
POINTS = np.array([0, 1.0, 1.5, 2.0, 2.3, 2.7, 3.0, 3.3, 3.7, 4.0], dtype=float)

#课程学分
CREDITS = {
    "高数": 4.5, "C语言": 3.0, "ESAP": 8.0, "思政": 2.5, "国安": 1.0, "形策": 2.0,
    "体育": 1.0, "劳动教育": 2.0, "创新创业": 2.0, "心理健康教育": 1.0,
}


#获取成员数据
def getScore():
    path = Path(__file__).resolve().parent.parent / "data" / "score.xlsx"
    members_read = pd.read_excel(path)
    return members_read


#分数->GPA
def GPA(scores: pd.Series) -> pd.Series:
    s = pd.to_numeric(scores, errors="coerce")
    idx = np.searchsorted(PERCENTAGE, s.to_numpy(), side="right") - 1
    idx = np.clip(idx, 0, len(POINTS) - 1)
    return pd.Series(POINTS[idx], index=scores.index).where(s.notna())


#平均GPA
def avgGPA(scores: pd.DataFrame) -> pd.Series:
    cols = [c for c in scores.columns if c in CREDITS]
    gp = scores[cols].apply(GPA)                  
    credits = pd.Series(CREDITS).reindex(cols)
    mask = gp.notna() & credits.notna()
    num = gp.mul(credits, axis=1).sum(axis=1)
    den = mask.mul(credits, axis=1).sum(axis=1)
    return num / den.replace(0, np.nan)


#主程序
if __name__ == "__main__":
    df = getScore()
    score_cols = [c for c in df.columns if c in CREDITS]
    df["平均绩点"] = avgGPA(df[score_cols])
    df[score_cols] = df[score_cols].apply(GPA)
    print(df.to_string(index=False))
