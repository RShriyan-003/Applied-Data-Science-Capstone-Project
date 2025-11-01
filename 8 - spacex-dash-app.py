# Import required libraries
import pandas as pd
import dash
from dash import html
from dash import dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read the airline data into pandas dataframe
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()
# Create a list of unique dropdown options of Launch Sites 
launch_sites = spacex_df['Launch Site'].unique()
dropdown_options = [{'label': site, 'value': site} for site in launch_sites]
dropdown_options.insert(0, {'label': 'All Sites', 'value': 'ALL'})
# Create a dash application
app = dash.Dash(__name__)

# Create an app layout
app.layout = html.Div(children=[html.H1('SpaceX Launch Records Dashboard',
                                        style={'textAlign': 'center', 'color': '#503D36',
                                               'font-size': 40}),
                                # TASK 1: Add a dropdown list to enable Launch Site selection
                                # The default select value is for ALL sites
                                dcc.Dropdown(id='site-dropdown',
                                             options= dropdown_options,
                                             value = 'ALL',
                                             placeholder = 'Select Site',
                                             searchable = True
                                             ),
                                html.Br(),

                                # TASK 2: Add a pie chart to show the total successful launches count for all sites
                                # If a specific launch site was selected, show the Success vs. Failed counts for the site
                                html.Div(dcc.Graph(id='success-pie-chart')),
                                html.Br(),

                                html.P("Payload range (Kg):"),
                                # TASK 3: Add a slider to select payload range
                                dcc.RangeSlider(id ='payload-slider',
                                                min = 0, max = 10000,
                                                step = 1000,
                                                value = [min_payload, max_payload]),

                                # TASK 4: Add a scatter chart to show the correlation between payload and launch success
                                html.Div(dcc.Graph(id='success-payload-scatter-chart')),
                                ])

# TASK 2:
# Add a callback function for `site-dropdown` as input, `success-pie-chart` as output
@app.callback(Output(component_id='success-pie-chart', component_property='figure'),
              Input(component_id='site-dropdown', component_property='value'))

def get_pie_chart(entered_site):
    filtered_df = spacex_df
    if entered_site == 'ALL':
        #data = filtered_df.groupby('Launch Site', as_index=False).count()
        data = filtered_df[['Launch Site', 'class']].groupby('Launch Site', as_index=False).value_counts()
        data = data[data['class']==1]
        fig = px.pie(data, values='count',
        names='Launch Site',
        title='Total Successful Launches For All Sites')
        #fig.update_traces(textinfo='value')
        return fig
    else:
        data = filtered_df[['Launch Site', 'class']].groupby('Launch Site', as_index=False).value_counts()
        data = data[data['Launch Site'] == entered_site]
        fig = px.pie(data, values='count',
        names='class',
        category_orders = {'class': [0, 1]},
        title=f'Total Successful Launches for site: {entered_site}')
        #fig.update_traces(textinfo='value')
        return fig
# TASK 4:
# Add a callback function for `site-dropdown` and `payload-slider` as inputs, `success-payload-scatter-chart` as output
@app.callback(Output(component_id='success-payload-scatter-chart', component_property='figure'),
              [Input(component_id='site-dropdown', component_property='value'),
               Input(component_id="payload-slider", component_property="value")
              ]
             )

def get_scatter_plot(entered_site, payload_range):
    filtered_df = spacex_df
    if entered_site == 'ALL':
        data = filtered_df[filtered_df['Payload Mass (kg)'].between(payload_range[0], payload_range[1])]
        fig = px.scatter(data,
        x = 'Payload Mass (kg)',
        y = 'class',
        color = 'Booster Version Category',
        title = 'Correlation Between Payload And Success For All Sites')
        return fig
    else:
        data = filtered_df[filtered_df['Launch Site'] == entered_site]
        data = data[data['Payload Mass (kg)'].between(payload_range[0], payload_range[1])]
        fig = px.scatter(data,
        x = 'Payload Mass (kg)',
        y = 'class',
        color = 'Booster Version Category',
        title = f'Correlation Between Payload And Success For Site {entered_site}')
        return fig

# Run the app
if __name__ == '__main__':
    app.run()


#Plotly Dashboard