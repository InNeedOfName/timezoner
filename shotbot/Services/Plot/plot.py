import io
import logging
from io import BytesIO

import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.offsetbox import OffsetImage,AnnotationBbox
import seaborn as sns

import Services.DataServices.get
import Services.Plot.prepare
from Services import ServiceConst

import pandas as pd

class Params:
    '''
    The methods which Plot
    '''
    def params(data):
        '''
        Defining the DataServices for the different subplots and the main Plot
        as well as the event colors and event shots
        args:
            DataServices(dict):                 takes in DataServices
        returns:
            kde_home,kde_ab,kde_ab(ax):    axis for the kdePlots
            targetPlot(ax):             axis for the targets by shooters Plot
            typePlot(ax):               axis for the shot type per team Plot
            tablePlt(ax):               axis for the table of the shots
            period(ax):                 axis for the targets by period Plot
            color_shots(dict):          the colors for the different types of shots
            event_colors(dict):         the colors for the different types of shot targets
        '''

        fig = plt.figure(figsize=(8,10))
        gs= gridspec.GridSpec(3, 3, figure=fig)

        kde_home =  fig.add_subplot(gs[0, 0])
        kde_combined = fig.add_subplot(gs[0, 1])
        kde_away = fig.add_subplot(gs[0, 2])
        targetPlot=  fig.add_subplot(gs[2, 0])
        typePlot=  fig.add_subplot(gs[1, 2])
        tablePlt = fig.add_subplot(gs[1,0])
        period = fig.add_subplot(gs[2,2])
        base_data=Services.DataServices.get.Data.base_data(data)
        date=base_data['date']
        venue=base_data['venue']
        home_team=ServiceConst.NHL_TEAMS.get(base_data['homeTeamId'])
        home_team_id=base_data['homeTeamId']
        away_team=ServiceConst.NHL_TEAMS.get(base_data['awayTeamId'])
        away_team_id=base_data['awayTeamId']
        gameId=base_data['gameId']
        plt.axis('off')
        cmap = plt.get_cmap('tab20c')
        event_colors = {'goal':plt.get_cmap('tab20c')(1%20), 'shot on goal':plt.get_cmap('tab20c')(3%20),'blocked shot':plt.get_cmap('tab20c')(5%20),'missed shot':plt.get_cmap('tab20c')(9%20)}
                #'teammate-blocked':cmap(7%20),'miss':cmap(9%20),'metal':cmap(11%20)}
        color_shots={'snap':'tab:red','wrist':'tab:blue','slap':'tab:green','tip-in':'tab:cyan','backhand':'tab:orange','poke':'tab:purple',
              'deflected':'tab:olive','wrap-around':'tab:pink','bat':'tab:brown','blocked':'tab:gray'}
        logging.info(f"Created the Plot param for game {gameId}")
        return {'gameId':gameId,'homeTeam':home_team,'awayTeam':away_team,'away_team_id':away_team_id,'home_team_id':home_team_id,'venue':venue,'date':date,
                'kde_home':kde_home,'kde_away':kde_away,'kde_combined':kde_combined,'targetPlot':targetPlot,'typePlot':typePlot,'tablePlt':tablePlt,'period':period,'event_colors':event_colors,'color_shots':color_shots,
                'fig':fig,'plt':plt}

class plot:


    def kde_plots(game_id, params):
        '''
                Plotting the kernel density estimation graphs
                '''
        img_rink = plt.imread("./rink.png")
        extent = [-43, 43, 0, 100]
        levels = 9
        thresh = 0.25
        fill = False
        plot_data = Services.Plot.prepare.Kde.prepare(game_id)
        home_axis, away_axis, combined_axis = params['kde_home'], params['kde_away'], params['kde_combined']
        home_df=pd.DataFrame(
                {'xPos': [-x[0] for x in plot_data[params['home_team_id']]],
                 'yPos': [x[1] for x in plot_data[params['home_team_id']]]})
        away_df=pd.DataFrame(
                {'xPos': [x[0] for x in plot_data[params['away_team_id']]],
                 'yPos': [-x[1] for x in plot_data[params['away_team_id']]]})
        home_axis.clear()
        away_axis.clear()
        combined_axis.clear()

        # Home team plot
        home_axis.imshow(img_rink, extent=extent, aspect='auto', zorder=1)
        home_axis.set_title(f"{params['homeTeam']}'s shotpositions")
        sns.kdeplot(
            data=home_df,
            warn_singular=False,
            x="yPos",
            y="xPos",
            levels=levels,
            thresh=thresh,
            fill=fill,
            ax=home_axis,
            color='red')
        home_axis.set_xlim(extent[0], extent[1])
        home_axis.set_ylim(extent[2], extent[3])
        #home_axis.axis('off')
        home_axis.set_xticks([])
        home_axis.set_yticks([])

        # Away team plot
        away_axis.imshow(img_rink, extent=extent, aspect='auto', zorder=1)
        away_axis.set_title(f"{params['awayTeam']}'s shotpositions")
        sns.kdeplot(
            data=away_df,
            warn_singular=False,
            x="yPos",
            y="xPos",
            levels=levels,
            thresh=thresh,
            fill=fill,
            ax=away_axis,
            color='blue')
        away_axis.set_xlim(extent[0], extent[1])
        away_axis.set_ylim(extent[2], extent[3])
        #away_axis.axis('off')
        away_axis.set_xticks([])
        away_axis.set_yticks([])

        # Combined plot
        combined_axis.imshow(img_rink, extent=extent, aspect='auto', zorder=1)
        combined_axis.set_title(f"Combined shotpositions")
        sns.kdeplot(
            data=home_df,
            warn_singular=False,
            x="yPos",
            y="xPos",
            levels=levels,
            thresh=thresh,
            fill=fill,
            ax=combined_axis,
            color='red',
            alpha=0.7)
        sns.kdeplot(
            data=away_df,
            warn_singular=False,
            x="yPos",
            y="xPos",
            levels=levels,
            thresh=thresh,
            fill=fill,
            ax=combined_axis,
            color='blue',
            alpha=0.7)
        combined_axis.set_xlim(extent[0], extent[1])
        combined_axis.set_ylim(extent[2], extent[3])
        #combined_axis.axis('off')
        combined_axis.set_xticks([])
        combined_axis.set_yticks([])

    def table(game_id,params):
        '''
        Plotting the table
        :param params:
        :return: table plot
        '''
        data=Services.Plot.prepare.table.prepare(game_id)
        df=pd.DataFrame(data=data,index=list(set().union(*[x.keys() for x in data.values()])))
        sort_order = ['total shots', 'goals', 'on goal', 'missed shots', 'blocked shots']
        df = df.reset_index().rename(columns={"index": ""})
        cols = [df.columns[1], df.columns[0], df.columns[2]]  # RowA, RowLabel, RowB
        df_ = df[cols]
        df_[df.columns[0]] = pd.Categorical(df[df.columns[0]], categories=sort_order, ordered=True)
        df_ = df_.sort_values(by=df.columns[0])


        axis = params['tablePlt']

        tbl = pd.plotting.table(
            axis, df_,
            loc='center',
            cellLoc='center',
            colWidths=[0.2, 0.8, 0.2],
            fontsize=12,
        )
        axis.axis("off")
        team_id_1 = df_.columns[0]  # First team ID
        team_id_2 = df_.columns[2]  # Second team ID
        for (row, col), cell in tbl.get_celld().items():
            if col == -1:  # This is the row label column
                cell.set_visible(False)
            cell.set_linewidth(0)


            if row == 0:
                if col == 0:
                    cell.set_text_props(text='')
                    logo_path = Services.DataServices.get.image.team_img(team_id_1)
                    img = logo_path
                    cell_bbox = cell.get_bbox()
                    imagebox = OffsetImage(img, zoom=0.05)
                    ab = AnnotationBbox(imagebox, (cell_bbox.x0 + cell_bbox.width / 2,
                                                   cell_bbox.y0 + cell_bbox.height / 2),
                                        frameon=False, box_alignment=(0.75, -3.7))
                    axis.add_artist(ab)
                elif col == 2:
                    cell.set_text_props(text='')
                    logo_path = Services.DataServices.get.image.team_img(team_id_2)
                    img = logo_path
                    cell_bbox = cell.get_bbox()
                    imagebox = OffsetImage(img, zoom=0.05)
                    ab = AnnotationBbox(imagebox, (cell_bbox.x0 + cell_bbox.width / 2,
                                                   cell_bbox.y0 + cell_bbox.height / 2),
                                        frameon=False, box_alignment=(-2, -3.7))
                    axis.add_artist(ab)

        tbl.auto_set_font_size(False)
        textstr = "Made with Python\nThanks to the NHL API"
        axis.text(1.2, -1, textstr, fontsize=10, verticalalignment='top')
        logging.info('Created table Plot')

        tbl.scale(1, 1.5)


    def targetPlot(game_id,params):
        '''
        Plotting the shot targets
        :param params:
        :return:
        '''
        data = Services.Plot.prepare.target.prepare(game_id)
        axis = params['targetPlot']
        labels= []
        x_pos = 0
        for team in data:
            for player in data[team]:
                bottom=0
                labels.append(Services.DataServices.get.Data.get_player_name(player))
                for shot in data[team][player]:
                    if shot=='total':
                        pass
                    else:
                        axis.bar(x_pos,data[team][player][shot],bottom=bottom,color=params['event_colors'].get(shot),label=Services.DataServices.get.Data.get_player_name(player))
                        bottom+=data[team][player][shot]
                # add img on top
                imagebox_pl = OffsetImage(Services.DataServices.get.image.player_img(player), zoom=0.05, resample=True)
                axis.add_artist(AnnotationBbox(imagebox_pl, (x_pos, bottom + 0.75), frameon=False))
                x_pos+=1
        axis.set_xticks(ticks=range(len(labels)), labels=labels)


        axis.spines['top'].set_visible(False)
        axis.spines['right'].set_visible(False)
        #axis.set_yticks([])  # Hide y-axis ticks

        # Optionally rotate labels if they overlap
        axis.tick_params(axis='x', rotation=-45)
        plt.setp(axis.xaxis.get_majorticklabels(), rotation=-45, ha='left')
        axis.set_title("Shots by target")
        return None

    def shotType(game_id,params):
        '''
        Plotting the shottypes in a bargraph
        :param params:
        :return:
        '''
        data = Services.Plot.prepare.shotType.prepare(game_id)
        axis = params['typePlot']
        bottom=0
        home,away=params['home_team_id'],params['away_team_id']
        max_val_home,max_val_away=sum(data[home].values()),sum(data[away].values())
        for shot in data[home]:
            val=data[home][shot]/max_val_home
            axis.bar(0,val,bottom=bottom,color=params['color_shots'].get(data[home][shot]),label=params['homeTeam'])
            bottom+=val
        bottom=0
        for shot in data[away]:
            val=data[away][shot]/max_val_away

            axis.bar(1,val,bottom=bottom,color=params['color_shots'].get(data[away][shot]),label=params['awayTeam'])
            bottom += val

        #axis.axis('off')
        axis.set_xticks(ticks=[0, 1], labels=[params['homeTeam'],params['awayTeam']])
        axis.set_yticks([0,0.25,0.5,0.75,1])
        axis.set_title("Shots by shottype(%)")
        handles, labels = [], []
        for shot_type, color in params['color_shots'].items():
            handles.append(plt.Line2D([0], [0], color=color, lw=4, label=shot_type))
            labels.append(shot_type)
            axis.legend(handles, labels,loc='center left', bbox_to_anchor=(-1,0.55), ncols=1,fontsize='small')


    def shotByPeriod(game_id,params):
        '''
        Plotting the shots by period
        :param params:
        :return:
        '''
        data = Services.Plot.prepare.shotsByPeriod.prepare(game_id)
        axis=params['period']
        unique_labels = {}
        # for team in data
        for key in data.keys():
            y_pos = {"P1": 2, "P2": 1, "P3": 0}
            # for period in data
            for period_key in data[key].keys():
                # for event in period
                bottom = 0

                for event_key in data[key][period_key]:

                    if event_key not in unique_labels: unique_labels[event_key] = params['event_colors'].get(event_key)
                    match params['home_team_id']:
                        case t if key==params['home_team_id']:
                            axis.barh(int(y_pos.get(period_key)), -int(data[key][period_key][event_key]),
                              left=bottom, label=period_key, color=params['event_colors'].get(event_key))
                            bottom -= data[key][period_key][event_key]
                        case t if key==params['away_team_id']:
                            axis.barh(int(y_pos.get(period_key)), int(data[key][period_key][event_key]),
                              left=bottom, label=period_key, color=params['event_colors'].get(event_key))
                            bottom += data[key][period_key][event_key]
        axis.axvline()
        max_val=max(max([sum(val.values()) for val in data[params['home_team_id']].values()],[sum(val.values()) for val in data[params['away_team_id']].values()]))
        plt.xlim(-int(max_val),int(max_val))

        axis.axis('off')
        axis.set_title("Shot targets by Regular Period")
        axis.text(0.20, 0, params['homeTeam'], transform=axis.transAxes,ha='left',va='top',fontsize=10)
        axis.text(0.8, 0, params['awayTeam'], transform=axis.transAxes, ha='right', va='top', fontsize=10)
        from matplotlib.patches import Patch
        legend_elements = [Patch(facecolor=color, label=label) for label, color in unique_labels.items()]
        axis.legend(handles=legend_elements, loc='center left', bbox_to_anchor=(-1,0.5), ncols=1,fontsize='small')


class create:

    def shotcard(game_id) -> BytesIO:
        '''
        Plotting the complete shotcard
        :return:
        '''
        params=Params.params(game_id)
        plot.kde_plots(game_id,params)
        plot.table(game_id,params)
        plot.shotByPeriod(game_id,params)
        plot.shotType(game_id,params)
        plot.targetPlot(game_id,params)
        title=(f"{params['homeTeam']} vs {params['awayTeam']} Shot overview\n{params['date']} - {params['venue']}")
        params['fig'].suptitle(title, fontsize=16)
        logging.info(f"Created final plot for game {params['gameId']}")
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        logging.info(f"saved final plot for game {params['gameId']}")
        buf.seek(0)
        return buf

