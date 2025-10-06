import logging

from Services.DataServices.transform import transform
import Services.DataServices.get
import Services.Plot.prepare
import Services.Plot.plot
import Services.Publish.post


if __name__ == '__main__':
    for game_id in Services.DataServices.get.Data.games_of_the_day():
        Services.Publish.post.make.post(Services.Plot.plot.Params.params(game_id),
                                        Services.Plot.plot.create.shotcard(game_id))
        logging.info(f'Published shotcard for game {game_id}')

    logging.info(f"Finished for today\n finished {len(Services.DataServices.get.Data.games_of_the_day())} games")
