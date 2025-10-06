from atproto import Client
from atproto import Client, models, client_utils
from typing import Dict
import os
from dotenv import load_dotenv
import logging


class prepare:

    def prepare(self):
        '''
        Prepare the bluesky client and load the username & password from the env
        :return:
        '''
        client = Client()
        load_dotenv()
        return client

    def message(params):
        '''
        Preparing the posted message
        args:
            params: The params of the game
        :return:
            Message text
        '''
        return f"Shot overview for {params['homeTeam']} vs {params['awayTeam']}\n"

    def tag(params):
        '''
             Preparing the tags of the posted Message
             args:
                 params: The params of the game
             :return:
                 Message tags
             '''
        return f"#{params['homeTeam']}vs{params['awayTeam']}"

    def altText(params):
        '''
             Preparing the alt text of the img
             args:
                 params: The params of the game
             :return:
                 Image Alt Text
             '''
        return f"{params['homeTeam']} vs {params['awayTeam']} shot overview"


class make:

    def post(params, buf):
        '''
        Posting the created messages and img
        args:
            :param buf: the image buffer
            :param params: the params of the game
        :return:
            Nothing, just posts
        '''
        client = Client()
        load_dotenv()
        client.login(os.environ.get('BLUESKY_USR'),
                     os.environ.get('BLUESKY_PW'))
        message = prepare.message(params)
        tag = prepare.tag(params)
        text = client_utils.TextBuilder().text(message).tag(tag, tag[1:])

        buf.seek(0)

        try:
            client.send_image(
                text=text,
                image=buf,
                image_alt=prepare.altText(params)
            )
            logging.info("Post successful!")
        except Exception as e:
            logging.error(f"Failed to post: {e}")