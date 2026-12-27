"""Ramsel: everything set by hand. Names and coordinates (x east, z south of the church of Houtvenne, in metres) as in hand/README.md."""
START=(1685,1023)                                                       # crossroads below the church
GONE=('A-terrein (2024) K Ramsel FC','Klein veld K Ramsel FC','U9-U8 terrein K R FC','Harmonie 6')     # one entry for the club; Harmonie 6 is Westmeerbeek
PLACES=[dict(name='K Ramsel FC',x=1402.0,z=1537.0,kind='pitch')]
# waypoints; the shortest way over the streets is filled in
RIDES=[('dorp','Round the village',[(1685,1023),(1483,1067),(1360,1082),(1432,1377),(1769,1306),(1762,1243),(1699,1063),(1685,1023)]),
 ('spoor','The old railway',[(1307,1650),(1254,1285),(1200,1002),(1143,610),(1138,152)]),
 ('noord','Hooilaar and back',[(1685,1023),(1551,520),(1369,-158),(1745,-26),(1987,58),(2463,226),(2252,637),(2037,789),(1752,988),(1685,1023)]),
 ('heuvels','Over the hills',[(1685,1023),(1360,1082),(1290,1414),(1360,1721),(1508,1663),(1834,1523),(1938,1742),(2026,1830),(2092,1914),(2303,1839),(2462,1775),(2506,1644),(2616,1640),(2641,1545),(2252,1292),(1899,1214),(1755,1206),(1685,1023)])]
PIGEONS=16
# hidden places: id: (x, z, radius or 0, name, sentence, clue)
SECRET={
 'claypit':(1563,1489,75,'The clay pit pond','A pond left where clay used to be dug.','South of the village, water fills a hole that people dug.'),
 'lake':(1824,420,95,'The long pond','The largest water on this side of the border.','North of the church, between two roads, lies more water than you would expect.'),
 'summit':(2204,1722,45,'The hills of Ramsel','Above 25 metres: higher than anything in Houtvenne.','Houtvenne has nothing this high. Climb in the south-east.'),
 'railway':(1200,1002,0,'The old railway','Trains used to run here. Now it is a cycle route.','A very straight path west of the village has no bends for a reason.'),
 'chapel':(1125,714,0,'The chapel on the Kapelleweg','A roadside chapel on the heritage list.','A street in the west is named after it.'),
 'shrine':(1866,1215,0,'The shrine with two benches','A small roadside shrine. Take a seat.','East of the village someone put two benches beside a shrine.'),
 'horses':(1632,1670,55,'The riding ground','An outdoor ring for horses.','Near the southern edge of the woods, horses go round and round.')}
TEXT={
 'Sint-Hubertuskerk':('The parish church, named after the patron saint of hunters.',),
 'S/Sgt Thomas J. Morrow':('A memorial beside the church.','Memorial to S/Sgt Thomas J. Morrow'),
 'Oud Gemeentehuis Ramsel':('The town hall from the days when Ramsel was a municipality of its own.','The old town hall'),
 'Kleiputsite':('A park around the old clay pits.','The clay pits'),
 'Vrije Basisschool De Bolster':('The primary school in the Schoolstraat.',),
 'Kleuterschool De Bolster':('Where the youngest of Ramsel start.','Nursery school De Bolster'),
 'KFC Ramsel':('Football in the middle of the village, next to the school.',),
 'K Ramsel FC':('Football beside the clay pits.',),
 'Dr. Van der Mieren Kris':('The doctor on the Ramselsesteenweg.','The doctor’s practice'),
 'Apotheek Peeters':('The pharmacy near the church.',),
 'Bakkerij Gezel - Peeters':('The bakery on the way out of the village to the north-east.',),
 'Ramselse Boekhandel':('Newspapers, books and a chat in the Stationsstraat.',),
 'Oud Ramsel':('A pub right behind the church.',),
 'Dancing Heuvelhof':('A dance hall at the edge of the village.',),
 'Bosuil':('Information board of a walking route.','Walking route Bosuil'),
 'roteinde speeltuin':('A playground in the Roteinde.','Playground Roteinde'),
 'Hotel Amethist':('The hotel, south of the centre.',),
 'Ramsel Nachtwinkel':('The night shop.',)}
