from io import BytesIO
from datetime import datetime
from Services import ServiceConst
import requests
import json
import logging
from typing import List
from PIL import Image
import cairosvg


class image:
    def team_img(team_id: int) -> Image.Image:
        '''
        looks up and returns team logo
        args:
            takes team Abbrev
        returns:
            the team image from svg as png
        '''
        try:
            team = ServiceConst.NHL_TEAMS.get(team_id)
            response = requests.get(f"https://assets.nhle.com/logos/nhl/svg/{team}_light.svg")
            logging.info(f'Fetched teamImg for team {team_id}')
            return Image.open(BytesIO(cairosvg.svg2png(bytestring=response.content)))
        except requests.RequestException as e:
            logging.error(f'Error in fetching teamImg for team {team_id}, error: {e}')

    def player_img(player_id: int) -> Image.Image:
        '''
        get a players headshot
            args:
                playerId
            returns:
                headshot as png
        '''
        try:
            headshot_url = json.loads(requests.get(f"{ServiceConst.BASE_URL}player/{player_id}/landing").content)['headshot']
            response = requests.get(headshot_url)
            logging.info(f'Fetched playerImg for player {player_id}')
            return Image.open(BytesIO(response.content))
        except requests.RequestException as e:
            logging.error(f'Error in fetching playerImg for player {player_id}, error: {e}')
            return Image.new('RGB', (1, 1))  # Return a blank image in case of failure

class Data:

    def base_data(gameId: int):
        '''
        For a gameId, get the teams iD,abbreviation and Name
        args:
            gameId
        returns:
            for both teams teamId,teamAbbrev,TeamName
        '''
        try:
            response = requests.get(f"{ServiceConst.BASE_URL}gamecenter/{gameId}/landing").json()
            logging.info(f'Fetched teamData for {gameId} ')
            return {'gameId':gameId,
                    'homeTeamId':response['homeTeam']['id'],
                    'awayTeamId':response['awayTeam']['id'],
                    'venue':response['venue']['default'],
                    'date':response['gameDate']
                    }
        except requests.RequestException as e:
            logging.error(f'Error when fetching team data for game {gameId},Error: {e}')
            return []

    def get_data(gameId:int):
        try:
            response = requests.get(f"{ServiceConst.BASE_URL}gamecenter/{gameId}/play-by-play").json()
            logging.info(f'fetched plays for game {gameId}')
            return response.get('plays', [])
        except requests.RequestException as e:
            logging.error(f'Error when fetching gameEvents from game {gameId},Error: {e}')
            return []

    def get_player_name(player_id: int) -> str:
        '''
        transform a playerId to to corresponding Name
        args:
            playerId
        returns:
            Playername in the shape C. Caufield
        '''
        try:
            response = requests.get(f"{ServiceConst.BASE_URL}player/{player_id}/landing").json()
            logging.info(f'transformed player {player_id} to name')
            return f"{response['firstName']['default'][0]}. {response['lastName']['default']}"
        except requests.RequestException as e:
            logging.error(f'Error when transforming playerId to name for player {player_id}')
            return "Unknown Player"

    def games_of_the_day():
        '''
        Get the games of the current date

        :return:
        list of gameIds of the current date
        '''
        try:
            result=[]
            day=datetime.today().strftime('%Y-%m-%d')
            response = requests.get(f"{ServiceConst.BASE_URL}schedule/now").json()['gameWeek']
            for entries in response:
                if entries['date'] == day:
                    for game in entries['games']:
                        result.append(game['id'])
                return result
        except requests.RequestException as e:
            logging.error(f'Error when fetching games for day {day}, Error: {e}')


