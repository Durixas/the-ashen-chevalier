"""Rean IV. Six-game combat. Half-open frames on the reference MV's 30 fps axis.
The renderer measures elapsed time at 60 Hz; all movement is native speed.
"""
shots=[
    # I. Ordine swings his blade. Grey and blue meet above the academy.
    (6773,'8',464.842,1.,(240,135,435)),
    (6829,'8',559.925,1.,(240,135,435)),
    # II. Repeat the challenge in the castle with a new pair of attacks.
    (6863,'n7',245.475,1.,(240,135,439)),
    # III. Rean flashes between his students and an archaism.
    (6941,'n9',46.242,1.,(240,135,444)),
    (6978,'n9',50.708,1.,(240,135,444)),
    # IV. The two pilots, now father vs son.
    (7013,'h9',221.108,1.,(240,135,442)),
    (7047,'h9',225.575,1.,(240,135,442)),
    # Reverie. Guard, rush, bind the blades, riposte.
    (7088,'n17',70.392,1.,(240,135,440)),
    (7140,'n16',74.175,1.,(240,135,440)),
    (7165,'n17',75.592,1.,(240,135,440)),
    (7198,'n17',80.308,1.,(240,135,440)),
    (7241,'n17',82.525,1.,(240,135,440)),
    # Horizon. Skip the empty ground, then keep the camera following the duel.
    # The native cuts, blade arcs and flashes live inside the two long takes.
    # 7347 turn, 7384 evade, 7402 counter, 7424 reverse, 7461 gold impact.
    (7312,'n23',22.775,1.,(240,131,422)),
    (7324,'n23',23.9913333,1.,(240,131,422)),
    # Source A is cleaner during the lock and Yun's landing. The native
    # reverse angle at 11.050 s is precisely ref frame 7540.
    (7496,'n22',9.58333,1.,(240,135,438)),
]
hits=[
    (6805,'slash'),(6829,'wind'),(6856,'hit'),
    (6889,'wind'),(6920,'slash'),(6930.5,'steel'),
    (6944,'wind'),(6953,'slash'),(6986,'wind'),(6997,'blast'),
    (7022,'slash'),(7047,'wind'),(7072,'steel'),
    (7102,'wind'),(7142,'slash'),(7165,'blast'),
    (7219,'lock'),(7267,'wind'),(7275,'steel'),(7296,'wind'),
    (7323,'slash'),(7340,'hit'),(7366,'slash'),(7387,'wind'),
    (7410.5,'hit'),(7440,'steel'),(7454,'slash'),(7461,'blast'),
    (7480,'wind'),(7501,'steel'),(7540,'steel'),(7568,'wind'),(7596,'step'),
]
