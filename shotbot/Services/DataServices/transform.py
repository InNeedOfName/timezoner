import Services
import Services.DataServices.util as Util
from collections import defaultdict

class transform:
    def game_data(gameId:int):
        '''
        Fetch the game data and create and output_dict
        args:
            gameId: gameId of the game
        return:
            output_dict with the game Information
        '''
        output_dict=defaultdict(list)
        game_data  =Services.DataServices.get.Data.get_data(gameId)
        for game in game_data:
            match game['typeDescKey']:
                case 'goal':
                    fixed_xPos, fixed_yPos = Util.NumUtil.position(game['homeTeamDefendingSide'],
                                                                   game['details']['xCoord'], game['details']['yCoord'])
                    event = {
                        'xPos': fixed_xPos,
                        'yPos': fixed_yPos,
                        'time': Util.NumUtil.time(game['periodDescriptor']['number'], game['timeInPeriod']),
                        'shotType': game['details']['shotType'],
                        'playerId': game['details']['scoringPlayerId'],
                        'goalieInNetId': game['details']['goalieInNetId'],
                        'eventOwnerTeamId': game['details']['eventOwnerTeamId'],
                    }
                    output_dict['goal'].append(event)
                    continue
                case 'shot-on-goal':
                    fixed_xPos,fixed_yPos = Util.NumUtil.position(game['homeTeamDefendingSide'],game['details']['xCoord'],game['details']['yCoord'])
                    event={
                        'xPos':fixed_xPos,
                        'yPos':fixed_yPos,
                        'time':Util.NumUtil.time(game['periodDescriptor']['number'],game['timeInPeriod']),
                        'shotType':game['details']['shotType'],
                        'playerId':game['details']['shootingPlayerId'],
                        'goalieInNetId':game['details']['goalieInNetId'],
                        'eventOwnerTeamId':game['details']['eventOwnerTeamId'],
                    }
                    output_dict['shot on goal'].append(event)
                    continue
                case 'missed-shot':
                    fixed_xPos,fixed_yPos = Util.NumUtil.position(game['homeTeamDefendingSide'],game['details']['xCoord'],game['details']['yCoord'])
                    event={
                    'xPos': fixed_xPos,
                    'yPos': fixed_yPos,
                    'time': Util.NumUtil.time(game['periodDescriptor']['number'], game['timeInPeriod']),
                    'shotType': game['details']['shotType'],
                    'playerId': game['details']['shootingPlayerId'],
                    'goalieInNetId': game['details']['goalieInNetId'],
                    'eventOwnerTeamId': game['details']['eventOwnerTeamId']
                        }
                    output_dict['missed shot'].append(event)
                    continue
                case 'blocked-shot':
                    fixed_xPos, fixed_yPos = Util.NumUtil.position(game['homeTeamDefendingSide'], game['details']['xCoord'],
                                                          game['details']['yCoord'])
                    event = {
                    'xPos': fixed_xPos,
                    'yPos': fixed_yPos,
                    'time': Util.NumUtil.time(game['periodDescriptor']['number'], game['timeInPeriod']),
                    'reason': game['details']['reason'],
                    'playerId': game['details']['shootingPlayerId'],
                    'blockingPlayerId': game['details']['blockingPlayerId'],
                    'eventOwnerTeamId': game['details']['eventOwnerTeamId']
                    }
                    output_dict['blocked shot'].append(event)
                    continue
                case _:
                    continue
        return output_dict