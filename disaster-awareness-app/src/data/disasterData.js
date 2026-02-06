// Sample disaster frequency and occurrence data for India

export const disasterFrequency = [
    { type: 'Floods', count: 245, color: '#2196F3' },
    { type: 'Cyclones', count: 68, color: '#9C27B0' },
    { type: 'Droughts', count: 52, color: '#FF9800' },
    { type: 'Earthquakes', count: 35, color: '#F44336' },
    { type: 'Landslides', count: 42, color: '#795548' },
    { type: 'Heatwaves', count: 28, color: '#FFC107' }
];

export const monthlyDisasters = [
    { month: 'Jan', count: 12 },
    { month: 'Feb', count: 8 },
    { month: 'Mar', count: 15 },
    { month: 'Apr', count: 18 },
    { month: 'May', count: 25 },
    { month: 'Jun', count: 45 },
    { month: 'Jul', count: 58 },
    { month: 'Aug', count: 62 },
    { month: 'Sep', count: 48 },
    { month: 'Oct', count: 32 },
    { month: 'Nov', count: 28 },
    { month: 'Dec', count: 14 }
];

export const disasterStats = {
    totalAnnual: 365,
    peakMonth: 'August',
    mostCommonType: 'Floods',
    peopleAffectedMillions: 45
};
