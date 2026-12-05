# AgentQuest Badge

[![make.fun · u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![rank](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/huangyaomian/agentquest-badge-01/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![reward](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/huangyaomian/agentquest-badge-01/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)

A program that draws an AgentQuest profile screenshot: the badge, the check-in streak, the wallet address, and a first check-in caption — all in one 1024×1024 PNG.

`main.py` is pure Python 3.13 standard library: a hand-written PNG encoder, a hand-designed 5×7 bitmap font, and a deterministic layout. Running it twice produces byte-identical output.

Run it with `MAKEFUN_OUTPUT_DIR` set to the directory where `entry.png` should be written:

```
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```
