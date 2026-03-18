import pandas as pd
import glob
import os

import plotly.express as px

files = glob.glob("*.csv")

dfs = []
for file in files:

    df = pd.read_csv(file)
    filename = os.path.basename(file)
    dfs.append(df)

df_all = pd.concat(dfs, ignore_index=True)

if __name__=='__main__':

    fig = px.line(
        df_all,
        x="racks",
        y="time",
        color="checkpoints",
        # line_dash="scenario",
        # facet_col="size",
        markers=True
    )

    fig.show()