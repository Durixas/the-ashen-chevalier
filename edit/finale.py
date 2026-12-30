from seq3 import x,h,U,W,ending
from act import n
# Raw shot references before the last trims. The approved print below already
# contains the portrait restoration and in-game UI cleanup. See Ending.csv.
memories=[
 h(8222,10,803.485,1,(236,107,339)),  # Valimar, salute
 h(8257,3,368.82,1,(229,108,313)),     # Juna
 x(8293,6,678.55,1,(236,108,345)),     # Altina
 h(8310,2,206.025,1,(220,105,304)),    # Towa
 n(8333,10,192.62,1,(235,103,328)),    # Alisa
 n(8369,26,47.807,1,(249,131,400)),  # Musse
 n(8386,27,78.099,1,(229,128.5,424)),  # Emma
 n(8403,28,84.172,1,(232,129,399)),  # Laura
 n(8422,29,42.797,1,(250,129,412)),  # Fie
 h(8441,9,764.28,1,(324,103,189)),     # Alfin
 h(8458,9,769.05,1,(298,106,214)),     # Elise
 h(8477,10,625.64,.97,(185,97,243))]   # Crow

# In-point in 60p frames of the approved 1040-frame cut, relative to frame
# 14441 of the master. Each shot can be retimed separately here.
starts = (0,70,142,176,222,294,328,362,398,434,466,500,546,562,578,594,610)
def ending_clip(frame):
    # After the title cut, ft(f) = 2*(f-960)-83.
    return x(8222+frame//2, 'ending-print', frame/60)
epilogue=[n(7610,18,91.59,1,(265,95,290)),
 n(7659,18,139.042,1,(256,91,267)),
 n(7721,18,143.267,.64,(256,91,267)), n(7792,18,169.04,1,(192,88,245)),
 *ending.shots,
 h(8055,10,834.30,1,W),
 h(8132,10,839.67,1,W),
 *(ending_clip(f) for f in starts)]
