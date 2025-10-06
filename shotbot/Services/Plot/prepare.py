from collections import defaultdict
from typing import List

import Services
import Services.DataServices.get
import Services.DataServices.transform

class Kde:

    def prepare(game_id:int):
        kde=defaultdict(list)
        input_data=Services.DataServices.transform.transform.game_data(game_id)
        for key in input_data.keys():
            for elem in input_data[key]:
                kde[elem['eventOwnerTeamId']].append([elem['xPos'],elem['yPos']])
        return kde

class table:
    def prepare(game_id:int):
        table = defaultdict(lambda: defaultdict(int))
        input_data=Services.DataServices.transform.transform.game_data(game_id)
        for key in input_data.keys():
            if key == 'goal':
                for elem in input_data[key]:
                    team = elem['eventOwnerTeamId']
                    table[team]['goals'] += 1
                    continue
            if key == 'shot on goal':
                for elem in input_data[key]:
                    team = elem['eventOwnerTeamId']
                    table[team]['on goal'] += 1
                    continue
            if key == 'missed shot':
                for elem in input_data[key]:
                    team = elem['eventOwnerTeamId']
                    table[team]['missed shots'] += 1
                    continue
            if key == 'blocked shot':
                for elem in input_data[key]:
                    team = elem['eventOwnerTeamId']
                    table[team]['blocked shots'] += 1
                continue
        for team in table:
            table[team]['total shots'] = (table[team]['goals'] +
                                          table[team]['on goal'] +
                                          table[team]['missed shots'] +
                                          table[team]['blocked shots'])

        return table


class shotType:

    def prepare(game_id:int):
        input_data=Services.DataServices.transform.transform.game_data(game_id)
        shotTypes=defaultdict(lambda: defaultdict(int))
        for key in input_data.keys():
            for elem in input_data[key]:
                shotTypes[elem['eventOwnerTeamId']][elem.get('shotType',"blocked")] +=1
        return shotTypes

class shotsByPeriod:
    def prepare(game_id:int):
        input_data = Services.DataServices.transform.transform.game_data(game_id)
        shotsByPeriod=defaultdict(lambda: defaultdict(lambda:defaultdict(int)))

        for key in input_data.keys():
            for elem in input_data[key]:
                match elem['time']:
                    case t if elem['time']<20:
                        shotsByPeriod[elem['eventOwnerTeamId']]['P1'][key]+=1
                    case t if 20<elem['time']<40:
                        shotsByPeriod[elem['eventOwnerTeamId']]['P2'][key] += 1
                    case t if 4 < elem['time'] < 60:
                        shotsByPeriod[elem['eventOwnerTeamId']]['P3'][key] += 1
                    case t if 60 < elem['time']:
                        shotsByPeriod[elem['eventOwnerTeamId']]['OT'][key] += 1
        return shotsByPeriod

class target:
    def prepare(game_id:int):
        target=defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
        input_data=Services.DataServices.transform.transform.game_data(game_id)
        for key in input_data.keys():
            for elem in input_data[key]:
                target[elem['eventOwnerTeamId']][elem['playerId']][key]+=1
                target[elem['eventOwnerTeamId']][elem['playerId']]['total']+=1
        target = {
            team_id: dict(sorted(players.items(),
                                 key=lambda item: item[1]['total'],
                                 reverse=True)[:4])
            for team_id, players in target.items()
        }
        return target



class basedata:
    def prepare(input_data:List[dict]):
        return Services.DataServices.Data.base_data(input_data)
