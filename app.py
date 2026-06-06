from pathlib import Path
import html
import re
import tempfile

import pandas as pd
import streamlit as st
from pyvis.network import Network
import streamlit.components.v1 as components

APP_DIR = Path(__file__).resolve().parent
NODES_PATH = APP_DIR / "nodes.csv"
EDGES_PATH = APP_DIR / "edges.csv"

EMBEDDED_NODES = [{'id': 'avantasia', 'label': 'Avantasia', 'type': 'project', 'description': 'Metal opera project founded by Tobias Sammet. Central node connecting guest singers musicians and related bands.'}, {'id': 'tobias_sammet', 'label': 'Tobias Sammet', 'type': 'artist', 'description': 'Founder composer and vocalist of Avantasia and Edguy.'}, {'id': 'edguy', 'label': 'Edguy', 'type': 'band', 'description': 'German power metal band fronted by Tobias Sammet.'}, {'id': 'jorn_lande', 'label': 'Jørn Lande', 'type': 'artist', 'description': 'Norwegian hard rock and metal vocalist known for Masterplan Jorn Ark Allen/Lande and Avantasia appearances.'}, {'id': 'masterplan', 'label': 'Masterplan', 'type': 'band', 'description': 'Power metal band co-founded by Roland Grapow and Uli Kusch. Jørn Lande was a major vocalist.'}, {'id': 'jorn_band', 'label': 'Jorn', 'type': 'band', 'description': 'Solo band and project of Jørn Lande.'}, {'id': 'ark', 'label': 'Ark', 'type': 'band', 'description': 'Progressive metal band featuring Jørn Lande.'}, {'id': 'vagabond', 'label': 'Vagabond', 'type': 'band', 'description': 'Norwegian hard rock band associated with Jørn Lande.'}, {'id': 'beyond_twilight', 'label': 'Beyond Twilight', 'type': 'band', 'description': 'Progressive metal project associated with Jørn Lande.'}, {'id': 'allen_lande', 'label': 'Allen/Lande', 'type': 'project', 'description': 'Melodic metal collaboration between Russell Allen and Jørn Lande with songs by Magnus Karlsson.'}, {'id': 'russell_allen', 'label': 'Russell Allen', 'type': 'artist', 'description': 'American vocalist of Symphony X and Allen/Lande.'}, {'id': 'symphony_x', 'label': 'Symphony X', 'type': 'band', 'description': 'American progressive metal band fronted by Russell Allen.'}, {'id': 'magnus_karlsson', 'label': 'Magnus Karlsson', 'type': 'artist', 'description': 'Swedish guitarist songwriter and producer known for Primal Fear Starbreaker Free Fall and Allen/Lande writing.'}, {'id': 'primal_fear', 'label': 'Primal Fear', 'type': 'band', 'description': 'German power metal band with Magnus Karlsson as guitarist.'}, {'id': 'starbreaker', 'label': 'Starbreaker', 'type': 'band', 'description': 'Melodic hard rock project with Tony Harnell and Magnus Karlsson.'}, {'id': 'michael_kiske', 'label': 'Michael Kiske', 'type': 'artist', 'description': 'German vocalist known for Helloween Unisonic Place Vendome and Avantasia.'}, {'id': 'helloween', 'label': 'Helloween', 'type': 'band', 'description': 'German power metal band linked to Michael Kiske Kai Hansen Roland Grapow and Uli Kusch.'}, {'id': 'unisonic', 'label': 'Unisonic', 'type': 'band', 'description': 'Power metal project with Michael Kiske and Kai Hansen.'}, {'id': 'place_vendome', 'label': 'Place Vendome', 'type': 'project', 'description': 'Melodic rock project featuring Michael Kiske.'}, {'id': 'kai_hansen', 'label': 'Kai Hansen', 'type': 'artist', 'description': 'German guitarist vocalist and songwriter linked to Helloween Gamma Ray Unisonic and Avantasia.'}, {'id': 'gamma_ray', 'label': 'Gamma Ray', 'type': 'band', 'description': 'German power metal band founded by Kai Hansen.'}, {'id': 'bob_catley', 'label': 'Bob Catley', 'type': 'artist', 'description': 'British vocalist known for Magnum and frequent Avantasia appearances.'}, {'id': 'magnum', 'label': 'Magnum', 'type': 'band', 'description': 'British melodic rock band fronted by Bob Catley.'}, {'id': 'hard_rain', 'label': 'Hard Rain', 'type': 'band', 'description': 'Project connected to Magnum members including Bob Catley.'}, {'id': 'eric_martin', 'label': 'Eric Martin', 'type': 'artist', 'description': 'American rock vocalist best known as the singer of Mr. Big and Avantasia guest.'}, {'id': 'mr_big', 'label': 'Mr. Big', 'type': 'band', 'description': 'American hard rock band fronted by Eric Martin.'}, {'id': 'geoff_tate', 'label': 'Geoff Tate', 'type': 'artist', 'description': 'American vocalist best known for Queensrÿche and Avantasia guest appearances.'}, {'id': 'queensryche', 'label': 'Queensrÿche', 'type': 'band', 'description': 'American progressive metal band formerly fronted by Geoff Tate.'}, {'id': 'ronnie_atkins', 'label': 'Ronnie Atkins', 'type': 'artist', 'description': 'Danish vocalist known for Pretty Maids Nordic Union and Avantasia.'}, {'id': 'pretty_maids', 'label': 'Pretty Maids', 'type': 'band', 'description': 'Danish hard rock and heavy metal band fronted by Ronnie Atkins.'}, {'id': 'nordic_union', 'label': 'Nordic Union', 'type': 'project', 'description': 'Melodic rock project with Ronnie Atkins and Erik Martensson.'}, {'id': 'erik_martensson', 'label': 'Erik Mårtensson', 'type': 'artist', 'description': 'Swedish vocalist guitarist producer linked to Eclipse W.E.T. and Nordic Union.'}, {'id': 'eclipse', 'label': 'Eclipse', 'type': 'band', 'description': 'Swedish hard rock band fronted by Erik Mårtensson.'}, {'id': 'wet', 'label': 'W.E.T.', 'type': 'project', 'description': 'Melodic rock supergroup with Jeff Scott Soto Erik Mårtensson and Robert Säll.'}, {'id': 'jeff_scott_soto', 'label': 'Jeff Scott Soto', 'type': 'artist', 'description': 'American vocalist linked to Talisman W.E.T. Sons of Apollo and Avantasia.'}, {'id': 'talisman', 'label': 'Talisman', 'type': 'band', 'description': 'Swedish melodic hard rock band fronted by Jeff Scott Soto.'}, {'id': 'sons_of_apollo', 'label': 'Sons of Apollo', 'type': 'band', 'description': 'Progressive metal supergroup featuring Jeff Scott Soto.'}, {'id': 'tommy_karevik', 'label': 'Tommy Karevik', 'type': 'artist', 'description': 'Swedish vocalist known for Kamelot Seventh Wonder and Avantasia.'}, {'id': 'kamelot', 'label': 'Kamelot', 'type': 'band', 'description': 'Symphonic power metal band fronted by Tommy Karevik after Roy Khan.'}, {'id': 'seventh_wonder', 'label': 'Seventh Wonder', 'type': 'band', 'description': 'Swedish progressive metal band fronted by Tommy Karevik.'}, {'id': 'roy_khan', 'label': 'Roy Khan', 'type': 'artist', 'description': 'Norwegian vocalist known for Kamelot Conception and Avantasia.'}, {'id': 'conception', 'label': 'Conception', 'type': 'band', 'description': 'Norwegian progressive metal band fronted by Roy Khan.'}, {'id': 'adrienne_cowan', 'label': 'Adrienne Cowan', 'type': 'artist', 'description': 'American vocalist known for Seven Spires Avantasia and guest work with metal projects.'}, {'id': 'seven_spires', 'label': 'Seven Spires', 'type': 'band', 'description': 'American symphonic metal band fronted by Adrienne Cowan.'}, {'id': 'sascha_paeth', 'label': 'Sascha Paeth', 'type': 'artist', 'description': 'German producer guitarist and songwriter linked to Avantasia Heavens Gate and numerous metal productions.'}, {'id': 'heavens_gate', 'label': 'Heavens Gate', 'type': 'band', 'description': 'German power metal band linked to Sascha Paeth.'}, {'id': 'masters_of_ceremony', 'label': 'Masters of Ceremony', 'type': 'project', 'description': "Sascha Paeth's Masters of Ceremony is a metal project led by Sascha Paeth."}, {'id': 'amanda_somerville', 'label': 'Amanda Somerville', 'type': 'artist', 'description': 'American vocalist songwriter and vocal coach linked to Avantasia Aina Trillium and Kiske/Somerville.'}, {'id': 'trillium', 'label': 'Trillium', 'type': 'project', 'description': 'Metal project fronted by Amanda Somerville.'}, {'id': 'kiske_somerville', 'label': 'Kiske/Somerville', 'type': 'project', 'description': 'Melodic rock metal project featuring Michael Kiske and Amanda Somerville.'}, {'id': 'aina', 'label': 'Aina', 'type': 'project', 'description': 'Metal opera project Days of Rising Doom with several Avantasia-adjacent musicians.'}, {'id': 'floor_jansen', 'label': 'Floor Jansen', 'type': 'artist', 'description': 'Dutch vocalist known for Nightwish After Forever ReVamp and Avantasia.'}, {'id': 'nightwish', 'label': 'Nightwish', 'type': 'band', 'description': 'Finnish symphonic metal band fronted by Floor Jansen.'}, {'id': 'after_forever', 'label': 'After Forever', 'type': 'band', 'description': 'Dutch symphonic metal band formerly fronted by Floor Jansen.'}, {'id': 'revamp', 'label': 'ReVamp', 'type': 'band', 'description': 'Dutch metal band founded by Floor Jansen.'}, {'id': 'herbie_langhans', 'label': 'Herbie Langhans', 'type': 'artist', 'description': 'German vocalist linked to Avantasia Firewind Sinbreed Radiant and Seventh Avenue.'}, {'id': 'firewind', 'label': 'Firewind', 'type': 'band', 'description': 'Greek power metal band that included Herbie Langhans as vocalist.'}, {'id': 'sinbreed', 'label': 'Sinbreed', 'type': 'band', 'description': 'German power metal band associated with Herbie Langhans.'}, {'id': 'radiant', 'label': 'Radiant', 'type': 'band', 'description': 'Melodic hard rock band featuring Herbie Langhans.'}, {'id': 'seventh_avenue', 'label': 'Seventh Avenue', 'type': 'band', 'description': 'German power metal band formerly featuring Herbie Langhans.'}, {'id': 'oliver_hartmann', 'label': 'Oliver Hartmann', 'type': 'artist', 'description': 'German vocalist guitarist linked to At Vance Hartmann and Avantasia.'}, {'id': 'at_vance', 'label': 'At Vance', 'type': 'band', 'description': 'Power metal band formerly fronted by Oliver Hartmann.'}, {'id': 'hartmann', 'label': 'Hartmann', 'type': 'band', 'description': 'Solo band project of Oliver Hartmann.'}, {'id': 'timo_tolkki', 'label': 'Timo Tolkki', 'type': 'artist', 'description': 'Finnish guitarist songwriter and producer known for Stratovarius and guest work.'}, {'id': 'stratovarius', 'label': 'Stratovarius', 'type': 'band', 'description': 'Finnish power metal band strongly associated with Timo Tolkki and Timo Kotipelto.'}, {'id': 'timo_kotipelto', 'label': 'Timo Kotipelto', 'type': 'artist', 'description': 'Finnish vocalist of Stratovarius and guest vocalist in metal projects.'}, {'id': 'sammet_collab', 'label': 'Rock Meets Classic', 'type': 'project', 'description': 'Live rock orchestral project with multiple hard rock and metal singers including Tobias Sammet appearances.'}, {'id': 'alice_cooper', 'label': 'Alice Cooper', 'type': 'artist', 'description': 'American shock rock singer who guested on Avantasia.'}, {'id': 'alice_cooper_band', 'label': 'Alice Cooper Band', 'type': 'band', 'description': "Rock band associated with Alice Cooper's early career."}, {'id': 'deef_snider', 'label': 'Dee Snider', 'type': 'artist', 'description': 'American vocalist known for Twisted Sister and Avantasia guest appearance.'}, {'id': 'twisted_sister', 'label': 'Twisted Sister', 'type': 'band', 'description': 'American heavy metal band fronted by Dee Snider.'}, {'id': 'lausmann', 'label': 'Miro', 'type': 'artist', 'description': 'Keyboardist arranger and producer Michael Rodenberg known as Miro, long associated with Avantasia.'}, {'id': 'miro_project', 'label': 'Miro production', 'type': 'project', 'description': 'Production and arranging work by Michael Rodenberg in European metal projects.'}]
EMBEDDED_EDGES = [{'source': 'avantasia', 'target': 'tobias_sammet', 'relation': 'founder', 'description': 'Tobias Sammet founded and leads Avantasia.'}, {'source': 'tobias_sammet', 'target': 'edguy', 'relation': 'vocalist', 'description': 'Tobias Sammet is the singer and main songwriter of Edguy.'}, {'source': 'avantasia', 'target': 'jorn_lande', 'relation': 'guest vocalist', 'description': 'Jørn Lande is one of the recurring Avantasia guest vocalists.'}, {'source': 'jorn_lande', 'target': 'masterplan', 'relation': 'vocalist', 'description': 'Jørn Lande was a major vocalist in Masterplan.'}, {'source': 'jorn_lande', 'target': 'jorn_band', 'relation': 'solo project', 'description': "Jorn is Jørn Lande's solo band and recording project."}, {'source': 'jorn_lande', 'target': 'ark', 'relation': 'vocalist', 'description': 'Jørn Lande sang with Ark.'}, {'source': 'jorn_lande', 'target': 'vagabond', 'relation': 'vocalist', 'description': 'Jørn Lande was associated with Vagabond.'}, {'source': 'jorn_lande', 'target': 'beyond_twilight', 'relation': 'vocalist', 'description': 'Jørn Lande appeared with Beyond Twilight.'}, {'source': 'jorn_lande', 'target': 'allen_lande', 'relation': 'duo project', 'description': 'Allen/Lande pairs Jørn Lande with Russell Allen.'}, {'source': 'russell_allen', 'target': 'allen_lande', 'relation': 'duo project', 'description': 'Russell Allen is the other lead vocalist of Allen/Lande.'}, {'source': 'russell_allen', 'target': 'symphony_x', 'relation': 'vocalist', 'description': 'Russell Allen fronts Symphony X.'}, {'source': 'allen_lande', 'target': 'magnus_karlsson', 'relation': 'songwriter/guitarist', 'description': 'Magnus Karlsson wrote and played on Allen/Lande material.'}, {'source': 'magnus_karlsson', 'target': 'primal_fear', 'relation': 'guitarist', 'description': 'Magnus Karlsson is linked to Primal Fear as guitarist.'}, {'source': 'magnus_karlsson', 'target': 'starbreaker', 'relation': 'guitarist/songwriter', 'description': 'Magnus Karlsson is a core member of Starbreaker.'}, {'source': 'avantasia', 'target': 'michael_kiske', 'relation': 'guest vocalist', 'description': 'Michael Kiske is a key Avantasia guest vocalist.'}, {'source': 'michael_kiske', 'target': 'helloween', 'relation': 'vocalist', 'description': 'Michael Kiske became famous as vocalist of Helloween.'}, {'source': 'michael_kiske', 'target': 'unisonic', 'relation': 'vocalist', 'description': 'Michael Kiske sang in Unisonic.'}, {'source': 'michael_kiske', 'target': 'place_vendome', 'relation': 'vocalist', 'description': 'Michael Kiske is the vocalist of Place Vendome.'}, {'source': 'michael_kiske', 'target': 'kiske_somerville', 'relation': 'duo project', 'description': 'Michael Kiske collaborated with Amanda Somerville in Kiske/Somerville.'}, {'source': 'kai_hansen', 'target': 'helloween', 'relation': 'guitarist/vocalist', 'description': 'Kai Hansen was a founding Helloween member.'}, {'source': 'kai_hansen', 'target': 'gamma_ray', 'relation': 'founder', 'description': 'Kai Hansen founded Gamma Ray.'}, {'source': 'kai_hansen', 'target': 'unisonic', 'relation': 'guitarist', 'description': 'Kai Hansen played with Michael Kiske in Unisonic.'}, {'source': 'avantasia', 'target': 'kai_hansen', 'relation': 'guest vocalist/guitarist', 'description': 'Kai Hansen appeared as an Avantasia guest.'}, {'source': 'avantasia', 'target': 'bob_catley', 'relation': 'guest vocalist', 'description': 'Bob Catley is a recurring Avantasia guest vocalist.'}, {'source': 'bob_catley', 'target': 'magnum', 'relation': 'vocalist', 'description': 'Bob Catley fronts Magnum.'}, {'source': 'bob_catley', 'target': 'hard_rain', 'relation': 'vocalist', 'description': 'Bob Catley is associated with Hard Rain.'}, {'source': 'avantasia', 'target': 'eric_martin', 'relation': 'guest vocalist', 'description': 'Eric Martin has appeared as an Avantasia guest.'}, {'source': 'eric_martin', 'target': 'mr_big', 'relation': 'vocalist', 'description': 'Eric Martin fronts Mr. Big.'}, {'source': 'avantasia', 'target': 'geoff_tate', 'relation': 'guest vocalist', 'description': 'Geoff Tate appeared as an Avantasia guest vocalist.'}, {'source': 'geoff_tate', 'target': 'queensryche', 'relation': 'vocalist', 'description': 'Geoff Tate is best known as former Queensrÿche vocalist.'}, {'source': 'avantasia', 'target': 'ronnie_atkins', 'relation': 'guest vocalist', 'description': 'Ronnie Atkins has appeared with Avantasia.'}, {'source': 'ronnie_atkins', 'target': 'pretty_maids', 'relation': 'vocalist', 'description': 'Ronnie Atkins fronts Pretty Maids.'}, {'source': 'ronnie_atkins', 'target': 'nordic_union', 'relation': 'vocalist', 'description': 'Ronnie Atkins sings in Nordic Union.'}, {'source': 'nordic_union', 'target': 'erik_martensson', 'relation': 'producer/songwriter', 'description': 'Erik Mårtensson is the other principal Nordic Union collaborator.'}, {'source': 'erik_martensson', 'target': 'eclipse', 'relation': 'vocalist/guitarist', 'description': 'Erik Mårtensson fronts Eclipse.'}, {'source': 'erik_martensson', 'target': 'wet', 'relation': 'vocalist/guitarist', 'description': 'Erik Mårtensson is part of W.E.T.'}, {'source': 'jeff_scott_soto', 'target': 'wet', 'relation': 'vocalist', 'description': 'Jeff Scott Soto sings in W.E.T.'}, {'source': 'jeff_scott_soto', 'target': 'talisman', 'relation': 'vocalist', 'description': 'Jeff Scott Soto fronted Talisman.'}, {'source': 'jeff_scott_soto', 'target': 'sons_of_apollo', 'relation': 'vocalist', 'description': 'Jeff Scott Soto sang in Sons of Apollo.'}, {'source': 'avantasia', 'target': 'jeff_scott_soto', 'relation': 'guest vocalist', 'description': 'Jeff Scott Soto appeared with Avantasia.'}, {'source': 'avantasia', 'target': 'tommy_karevik', 'relation': 'guest vocalist', 'description': 'Tommy Karevik is part of newer Avantasia guest activity.'}, {'source': 'tommy_karevik', 'target': 'kamelot', 'relation': 'vocalist', 'description': 'Tommy Karevik fronts Kamelot.'}, {'source': 'tommy_karevik', 'target': 'seventh_wonder', 'relation': 'vocalist', 'description': 'Tommy Karevik fronts Seventh Wonder.'}, {'source': 'roy_khan', 'target': 'kamelot', 'relation': 'former vocalist', 'description': "Roy Khan was Kamelot's vocalist before Tommy Karevik."}, {'source': 'roy_khan', 'target': 'conception', 'relation': 'vocalist', 'description': 'Roy Khan fronts Conception.'}, {'source': 'avantasia', 'target': 'roy_khan', 'relation': 'guest vocalist', 'description': 'Roy Khan appeared as an Avantasia guest.'}, {'source': 'avantasia', 'target': 'adrienne_cowan', 'relation': 'guest vocalist', 'description': 'Adrienne Cowan appears in newer Avantasia activity.'}, {'source': 'adrienne_cowan', 'target': 'seven_spires', 'relation': 'vocalist', 'description': 'Adrienne Cowan fronts Seven Spires.'}, {'source': 'adrienne_cowan', 'target': 'sascha_paeth', 'relation': 'collaboration', 'description': 'Adrienne Cowan has worked in Sascha Paeth related metal circles.'}, {'source': 'avantasia', 'target': 'sascha_paeth', 'relation': 'guitarist/producer', 'description': 'Sascha Paeth is a central Avantasia guitarist producer and collaborator.'}, {'source': 'sascha_paeth', 'target': 'heavens_gate', 'relation': 'guitarist', 'description': 'Sascha Paeth played guitar in Heavens Gate.'}, {'source': 'sascha_paeth', 'target': 'masters_of_ceremony', 'relation': 'leader', 'description': 'Sascha Paeth leads Masters of Ceremony.'}, {'source': 'sascha_paeth', 'target': 'aina', 'relation': 'producer/guitarist', 'description': 'Sascha Paeth contributed to the Aina metal opera project.'}, {'source': 'avantasia', 'target': 'amanda_somerville', 'relation': 'vocalist/vocal coach', 'description': 'Amanda Somerville contributed vocals and vocal work around Avantasia.'}, {'source': 'amanda_somerville', 'target': 'trillium', 'relation': 'vocalist', 'description': 'Amanda Somerville fronts Trillium.'}, {'source': 'amanda_somerville', 'target': 'kiske_somerville', 'relation': 'vocalist', 'description': 'Amanda Somerville collaborated with Michael Kiske in Kiske/Somerville.'}, {'source': 'amanda_somerville', 'target': 'aina', 'relation': 'vocalist', 'description': 'Amanda Somerville contributed to Aina.'}, {'source': 'avantasia', 'target': 'floor_jansen', 'relation': 'guest vocalist', 'description': 'Floor Jansen has appeared as an Avantasia guest vocalist.'}, {'source': 'floor_jansen', 'target': 'nightwish', 'relation': 'vocalist', 'description': 'Floor Jansen fronts Nightwish.'}, {'source': 'floor_jansen', 'target': 'after_forever', 'relation': 'vocalist', 'description': 'Floor Jansen fronted After Forever.'}, {'source': 'floor_jansen', 'target': 'revamp', 'relation': 'founder/vocalist', 'description': 'Floor Jansen founded and fronted ReVamp.'}, {'source': 'avantasia', 'target': 'herbie_langhans', 'relation': 'guest vocalist/bassist', 'description': 'Herbie Langhans has worked with Avantasia as guest musician and vocalist.'}, {'source': 'herbie_langhans', 'target': 'firewind', 'relation': 'vocalist', 'description': 'Herbie Langhans sang for Firewind.'}, {'source': 'herbie_langhans', 'target': 'sinbreed', 'relation': 'vocalist', 'description': 'Herbie Langhans sang in Sinbreed.'}, {'source': 'herbie_langhans', 'target': 'radiant', 'relation': 'vocalist', 'description': 'Herbie Langhans sings in Radiant.'}, {'source': 'herbie_langhans', 'target': 'seventh_avenue', 'relation': 'vocalist', 'description': 'Herbie Langhans sang in Seventh Avenue.'}, {'source': 'avantasia', 'target': 'oliver_hartmann', 'relation': 'guitarist/vocalist', 'description': 'Oliver Hartmann has been a live and studio collaborator with Avantasia.'}, {'source': 'oliver_hartmann', 'target': 'at_vance', 'relation': 'vocalist', 'description': 'Oliver Hartmann sang in At Vance.'}, {'source': 'oliver_hartmann', 'target': 'hartmann', 'relation': 'solo band', 'description': "Hartmann is Oliver Hartmann's solo band."}, {'source': 'avantasia', 'target': 'timo_tolkki', 'relation': 'guest guitarist', 'description': 'Timo Tolkki appeared as guest guitarist on early Avantasia material.'}, {'source': 'timo_tolkki', 'target': 'stratovarius', 'relation': 'guitarist/songwriter', 'description': 'Timo Tolkki was a central Stratovarius guitarist and songwriter.'}, {'source': 'timo_kotipelto', 'target': 'stratovarius', 'relation': 'vocalist', 'description': 'Timo Kotipelto fronts Stratovarius.'}, {'source': 'avantasia', 'target': 'alice_cooper', 'relation': 'guest vocalist', 'description': 'Alice Cooper appeared as a guest vocalist on Avantasia.'}, {'source': 'alice_cooper', 'target': 'alice_cooper_band', 'relation': 'vocalist', 'description': 'Alice Cooper is associated with the Alice Cooper Band.'}, {'source': 'avantasia', 'target': 'deef_snider', 'relation': 'guest vocalist', 'description': 'Dee Snider appeared as a guest vocalist on Avantasia.'}, {'source': 'deef_snider', 'target': 'twisted_sister', 'relation': 'vocalist', 'description': 'Dee Snider fronts Twisted Sister.'}, {'source': 'avantasia', 'target': 'lausmann', 'relation': 'keyboardist/arranger', 'description': 'Miro is a long-time Avantasia keyboardist arranger and producer collaborator.'}, {'source': 'lausmann', 'target': 'miro_project', 'relation': 'producer/arranger', 'description': "Miro's production and arranging work links many European metal productions."}, {'source': 'tobias_sammet', 'target': 'sammet_collab', 'relation': 'live project', 'description': 'Tobias Sammet has appeared in Rock Meets Classic contexts.'}, {'source': 'helloween', 'target': 'masterplan', 'relation': 'member history', 'description': 'Masterplan connects to Helloween through Roland Grapow and Uli Kusch.'}, {'source': 'helloween', 'target': 'gamma_ray', 'relation': 'member history', 'description': 'Gamma Ray connects to Helloween through Kai Hansen.'}, {'source': 'helloween', 'target': 'unisonic', 'relation': 'member history', 'description': 'Unisonic reconnects Michael Kiske and Kai Hansen from the Helloween family.'}, {'source': 'kiske_somerville', 'target': 'place_vendome', 'relation': 'shared vocalist', 'description': 'Both projects are linked through Michael Kiske.'}, {'source': 'primal_fear', 'target': 'sinner', 'relation': 'related scene', 'description': 'Primal Fear belongs to the German power metal scene linked to Sinner members.'}]

st.set_page_config(page_title="Avantasia Collaboration Network", layout="wide")

TYPE_COLORS = {"project": "#d99000", "album": "#c084fc", "artist": "#6aa6ff", "band": "#8bd17c"}
TYPE_SHAPES = {"project": "star", "album": "diamond", "artist": "dot", "band": "box"}


def clean_text(value: object) -> str:
    if value is None:
        return ""
    text = str(value)
    text = html.unescape(text)
    text = re.sub(r"<\s*br\s*/?\s*>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("\\n", "\n")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    return "\n".join([line for line in lines if line]).strip()


def read_csv_robust(path: Path, required: set[str]) -> pd.DataFrame:
    last_exc = None
    for kwargs in [
        dict(dtype=str, keep_default_na=False),
        dict(dtype=str, keep_default_na=False, engine="python", on_bad_lines="warn"),
    ]:
        try:
            df = pd.read_csv(path, **kwargs).fillna("")
            if required.issubset(df.columns):
                return df
        except Exception as exc:
            last_exc = exc
    raise RuntimeError(f"CSV parse failed for {path.name}: {last_exc}")


@st.cache_data
def load_tables():
    required_nodes = {"id", "label", "type", "description"}
    required_edges = {"source", "target", "relation", "description"}
    used_fallback = False
    fallback_message = ""
    try:
        if not NODES_PATH.exists() or not EDGES_PATH.exists():
            raise FileNotFoundError("nodes.csv or edges.csv missing")
        nodes = read_csv_robust(NODES_PATH, required_nodes)
        edges = read_csv_robust(EDGES_PATH, required_edges)
    except Exception as exc:
        used_fallback = True
        nodes = pd.DataFrame(EMBEDDED_NODES)
        edges = pd.DataFrame(EMBEDDED_EDGES)
        fallback_message = str(exc)
    for col in ["id", "label", "type", "description"]:
        if col not in nodes.columns:
            nodes[col] = ""
    for col in ["source", "target", "relation", "description"]:
        if col not in edges.columns:
            edges[col] = ""
    nodes = nodes[["id", "label", "type", "description"]].copy()
    edges = edges[["source", "target", "relation", "description"]].copy()
    for col in nodes.columns:
        nodes[col] = nodes[col].map(clean_text)
    for col in edges.columns:
        edges[col] = edges[col].map(clean_text)
    known = set(nodes["id"])
    endpoints = set(edges["source"]).union(edges["target"])
    missing_ids = sorted(x for x in endpoints - known if x)
    if missing_ids:
        extra = pd.DataFrame({
            "id": missing_ids,
            "label": [x.replace("_", " ").title() for x in missing_ids],
            "type": ["project"] * len(missing_ids),
            "description": ["Placeholder node auto-created because it appears in edges.csv but not nodes.csv." for _ in missing_ids],
        })
        nodes = pd.concat([nodes, extra], ignore_index=True)
    return nodes, edges, used_fallback, fallback_message


def tooltip_lines(title: str, rows: list[tuple[str, str]]) -> str:
    parts = [clean_text(title), ""]
    for key, value in rows:
        value = clean_text(value)
        if value:
            parts.append(f"{clean_text(key)}: {value}")
    return "\n".join(parts)


def build_network(nodes_df: pd.DataFrame, edges_df: pd.DataFrame, show_edge_labels: bool, physics_strength: int):
    net = Network(height="760px", width="100%", bgcolor="#ffffff", font_color="#222222", directed=False)
    net.barnes_hut(gravity=-physics_strength, central_gravity=0.18, spring_length=160, spring_strength=0.035, damping=0.35, overlap=0.4)
    degree = pd.concat([edges_df["source"], edges_df["target"]]).value_counts().to_dict() if not edges_df.empty else {}
    for _, row in nodes_df.iterrows():
        node_id = row["id"]
        ntype = row.get("type", "project")
        size = 20 + min(35, degree.get(node_id, 0) * 2)
        if node_id == "avantasia":
            size = 55
        title = tooltip_lines(row["label"], [("Type", ntype), ("Description", row.get("description", "")), ("Connections", str(degree.get(node_id, 0)))])
        net.add_node(node_id, label=row["label"], title=title, color=TYPE_COLORS.get(ntype, "#cccccc"), shape=TYPE_SHAPES.get(ntype, "dot"), size=size)
    node_label = nodes_df.set_index("id")["label"].to_dict()
    for _, row in edges_df.iterrows():
        label = row["relation"] if show_edge_labels else ""
        edge_title = f"{node_label.get(row['source'], row['source'])} ↔ {node_label.get(row['target'], row['target'])}"
        title = tooltip_lines(edge_title, [("Relation", row["relation"]), ("Description", row.get("description", ""))])
        net.add_edge(row["source"], row["target"], label=label, title=title, width=2)
    net.set_options("""{
      "interaction": {"hover": true, "tooltipDelay": 120, "hideEdgesOnDrag": false, "navigationButtons": true, "keyboard": true},
      "nodes": {"borderWidth": 1, "font": {"size": 18, "face": "arial", "strokeWidth": 3, "strokeColor": "#ffffff"}},
      "edges": {"smooth": {"type": "dynamic"}, "font": {"size": 13, "align": "middle", "strokeWidth": 4, "strokeColor": "#ffffff"}, "color": {"color": "#777777", "highlight": "#cc8800", "hover": "#cc8800"}},
      "physics": {"enabled": true, "stabilization": {"iterations": 250, "fit": true}}
    }""")
    return net


def render_net(net: Network):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        net.save_graph(f.name)
        html_doc = Path(f.name).read_text(encoding="utf-8")
    html_doc = html_doc.replace("</head>", """
    <style>
      div.vis-tooltip { white-space: pre-wrap !important; max-width: min(420px, 86vw) !important; overflow-wrap: anywhere !important; line-height: 1.35 !important; font-family: Arial, sans-serif !important; font-size: 14px !important; padding: 10px 12px !important; border-radius: 8px !important; }
    </style>
    </head>
    """)
    components.html(html_doc, height=790, scrolling=True)


def detail_card(title: str, rows: list[tuple[str, str]]):
    st.markdown(f"### {clean_text(title)}")
    for key, value in rows:
        value = clean_text(value)
        if value:
            st.markdown(f"**{clean_text(key)}**")
            st.write(value)


nodes, edges, used_fallback, fallback_message = load_tables()

st.title("Avantasia Collaboration Network")
st.caption("Expanded interactive physics map of Avantasia guests, bands, side projects, albums and cross-links. Flat files only: app.py, nodes.csv, edges.csv.")
if used_fallback:
    st.warning("CSV loading failed, so the app is using its embedded backup dataset instead of crashing. Replace nodes.csv and edges.csv from the ZIP when convenient. Details: " + fallback_message)
st.write(f"Showing **{len(nodes)} nodes** and **{len(edges)} relationships**.")

with st.sidebar:
    st.header("Graph controls")
    selected_types = st.multiselect("Node types", sorted(nodes["type"].unique()), default=sorted(nodes["type"].unique()))
    show_edge_labels = st.checkbox("Show relationship labels on graph", value=False, help="Turn off on mobile; labels can become visually crowded.")
    physics_strength = st.slider("Physics repulsion", min_value=1200, max_value=9000, value=4200, step=400)
    st.caption("Hover/tap nodes or edges for a plain-text tooltip. Use the panels below for readable details.")

nodes_f = nodes[nodes["type"].isin(selected_types)].copy()
valid_ids = set(nodes_f["id"])
edges_f = edges[edges["source"].isin(valid_ids) & edges["target"].isin(valid_ids)].copy()

net = build_network(nodes_f, edges_f, show_edge_labels, physics_strength)
render_net(net)

st.divider()
col1, col2 = st.columns(2)
node_label_all = nodes.set_index("id")["label"].to_dict()

with col1:
    st.subheader("Node details")
    label_to_id = dict(zip(nodes_f["label"], nodes_f["id"]))
    label_choices = sorted(label_to_id)
    default_idx = label_choices.index("Avantasia") if "Avantasia" in label_choices else 0
    chosen_label = st.selectbox("Select artist, band or project", label_choices, index=default_idx)
    nrow = nodes_f[nodes_f["id"] == label_to_id[chosen_label]].iloc[0]
    connected = edges_f[(edges_f["source"] == nrow["id"]) | (edges_f["target"] == nrow["id"])]
    detail_card(nrow["label"], [("Type", nrow["type"]), ("Description", nrow["description"]), ("Number of visible links", str(len(connected)))])
    if not connected.empty:
        st.markdown("**Visible links**")
        for _, e in connected.sort_values("relation").head(80).iterrows():
            other = e["target"] if e["source"] == nrow["id"] else e["source"]
            st.write(f"• {node_label_all.get(other, other)} — {e['relation']}")

with col2:
    st.subheader("Relationship details")
    edge_labels = []
    edge_map = {}
    for i, e in edges_f.reset_index(drop=True).iterrows():
        txt = f"{node_label_all.get(e['source'], e['source'])} ↔ {node_label_all.get(e['target'], e['target'])} — {e['relation']}"
        edge_labels.append(txt)
        edge_map[txt] = i
    if edge_labels:
        chosen_edge = st.selectbox("Select relationship", edge_labels)
        erow = edges_f.reset_index(drop=True).iloc[edge_map[chosen_edge]]
        detail_card(f"{node_label_all.get(erow['source'], erow['source'])} ↔ {node_label_all.get(erow['target'], erow['target'])}", [("Relation", erow["relation"]), ("Description", erow["description"])])
    else:
        st.info("No relationships visible with the current filters.")

st.divider()
st.subheader("Edit the dataset")
st.write("To extend the map, edit nodes.csv and edges.csv. Keep IDs stable and use plain text in description fields. If a CSV edit breaks parsing, the app will keep running from its embedded backup dataset instead of crashing.")
