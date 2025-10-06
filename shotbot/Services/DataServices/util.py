import logging
from typing import Dict, Tuple


class NumUtil:

    def max_val(d1: Dict[str, Dict[str, int]], d2: Dict[str, Dict[str, int]]) -> int:
        """
        Getting the max val of 2 dicts
        args:
            d1,d2 Input dicts
        returns:
            int: the max Value from the dicts
        """
        return max(max([sum(x.values()) for x in d1.values()]), max([sum(x.values()) for x in d2.values()]))

    def time(period: int, time: str) -> float:
        """
        transform time from string to a float while adapting to the periods
        args:
            period
            time 
        return:
            time as a float
        """
        _time = str((period - 1) * 2 + int(time[:1])) + time[1:]
        mins, secs = _time.split(":")
        logging.info(f'Fixed time for {period},{time}')
        return int(mins) + (int(secs) / 60)

    def position(side: str, x_pos: int, y_pos: int) -> Tuple[int, int]:
        """
        Change xPos,yPos so both teams get one side of the ice 
        in respect to playing direction.
        args:
            side    side of the homeDefendingSide
            x_pos   Position of the player on the x-axis
            y_pos   Position of the player on the y-axis
        returns
            x_pos,y_pos as transformed values
        """
        logging.info(f'Attempting to fix positions {x_pos},{y_pos}')
        if side == 'left':
            x_pos, y_pos = -x_pos, -y_pos
            logging.info(f'Fixed positions {x_pos},{y_pos}')
        return x_pos, y_pos
