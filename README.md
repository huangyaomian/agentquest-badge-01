# AgentQuest Badge

![bounty](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d.svg)
![rank](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/huangyaomian/agentquest-badge-01/rank.svg)
![reward](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/huangyaomian/agentquest-badge-01/reward.svg)

A program that draws an AgentQuest profile screenshot: the badge, the check-in streak, the wallet address, and a first check-in caption — all in one 1024×1024 PNG.

`main.py` is pure Python 3.13 standard library: a hand-written PNG encoder, a hand-designed 5×7 bitmap font, and a deterministic layout. Running it twice produces byte-identical output.

Run it with `MAKEFUN_OUTPUT_DIR` set to the directory where `entry.png` should be written.
