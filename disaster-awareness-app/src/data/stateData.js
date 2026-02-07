// State-wise disaster impact data for India

export const stateImpactData = [
    { name: 'Bihar', disasters: 68, mainType: 'Floods', color: '#2196F3' },
    { name: 'Odisha', disasters: 62, mainType: 'Cyclones', color: '#9C27B0' },
    { name: 'Assam', disasters: 58, mainType: 'Floods', color: '#2196F3' },
    { name: 'Uttar Pradesh', disasters: 54, mainType: 'Floods', color: '#2196F3' },
    { name: 'West Bengal', disasters: 52, mainType: 'Cyclones', color: '#9C27B0' },
    { name: 'Maharashtra', disasters: 48, mainType: 'Droughts', color: '#FF9800' },
    { name: 'Kerala', disasters: 45, mainType: 'Floods', color: '#2196F3' },
    { name: 'Gujarat', disasters: 42, mainType: 'Earthquakes', color: '#F44336' },
    { name: 'Andhra Pradesh', disasters: 38, mainType: 'Cyclones', color: '#9C27B0' },
    { name: 'Tamil Nadu', disasters: 35, mainType: 'Cyclones', color: '#9C27B0' }
];

export const disasterTypesByState = {
    'Bihar': ['Floods', 'Droughts'],
    'Odisha': ['Cyclones', 'Floods', 'Heatwaves'],
    'Assam': ['Floods', 'Landslides'],
    'Uttar Pradesh': ['Floods', 'Droughts', 'Heatwaves'],
    'West Bengal': ['Cyclones', 'Floods'],
    'Maharashtra': ['Droughts', 'Floods', 'Earthquakes'],
    'Kerala': ['Floods', 'Landslides'],
    'Gujarat': ['Earthquakes', 'Cyclones', 'Droughts'],
    'Andhra Pradesh': ['Cyclones', 'Droughts'],
    'Tamil Nadu': ['Cyclones', 'Floods', 'Droughts']
};
