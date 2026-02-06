"""Demo data for India disaster management sample dashboard."""

import pandas as pd


def get_disaster_frequency_by_month():
    """
    Get sample data showing disaster frequency by month in India.
    
    Reflects realistic seasonal patterns:
    - Monsoon months (June-September) have higher flood/cyclone incidents
    - Pre-monsoon months (March-May) show heat waves and some cyclones
    - Post-monsoon (October-November) shows cyclones in east coast
    - Winter months show fewer disasters but some earthquakes
    
    Returns:
        DataFrame with columns: Month, Disaster_Count
    """
    data = {
        'Month': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        'Disaster_Count': [12, 8, 15, 18, 25, 45, 58, 62, 48, 32, 28, 14]
    }
    return pd.DataFrame(data)


def get_most_affected_states():
    """
    Get sample data showing most disaster-affected states in India.
    
    Based on historical disaster patterns in India:
    - Bihar: Floods (Ganges, Kosi river)
    - Odisha: Cyclones (eastern coast), floods
    - Assam: Floods (Brahmaputra), landslides
    - Uttar Pradesh: Floods, droughts
    - West Bengal: Cyclones, floods
    - Maharashtra: Floods, droughts, earthquakes
    - Kerala: Floods, landslides
    - Gujarat: Earthquakes, cyclones, floods
    - Andhra Pradesh: Cyclones, droughts
    - Tamil Nadu: Cyclones, floods
    
    Returns:
        DataFrame with columns: State, Disaster_Count
    """
    data = {
        'State': [
            'Bihar', 'Odisha', 'Assam', 'Uttar Pradesh', 'West Bengal',
            'Maharashtra', 'Kerala', 'Gujarat', 'Andhra Pradesh', 'Tamil Nadu'
        ],
        'Disaster_Count': [68, 62, 58, 54, 52, 48, 45, 42, 38, 35]
    }
    return pd.DataFrame(data)


def get_state_disaster_map_data():
    """
    Get comprehensive state-level disaster data for map visualization.
    
    Returns all Indian states with disaster counts and risk levels
    for interactive choropleth map display.
    
    Risk levels:
    - High (Red): >= 50 disasters/year
    - Medium (Orange): 30-49 disasters/year  
    - Low (Green): < 30 disasters/year
    
    Returns:
        DataFrame with columns: State, Disaster_Count, Risk_Level
    """
    data = {
        'State': [
            # High risk states (>= 50)
            'Bihar', 'Odisha', 'Assam', 'Uttar Pradesh', 'West Bengal',
            # Medium risk states (30-49)
            'Maharashtra', 'Kerala', 'Gujarat', 'Andhra Pradesh', 'Tamil Nadu',
            'Madhya Pradesh', 'Jharkhand', 'Chhattisgarh', 'Rajasthan',
            # Low risk states (< 30)
            'Karnataka', 'Punjab', 'Haryana', 'Uttarakhand', 'Himachal Pradesh',
            'Jammu and Kashmir', 'Telangana', 'Goa', 'Tripura', 'Meghalaya',
            'Manipur', 'Mizoram', 'Nagaland', 'Arunachal Pradesh', 'Sikkim'
        ],
        'Disaster_Count': [
            # High risk
            68, 62, 58, 54, 52,
            # Medium risk
            48, 45, 42, 38, 35, 32, 31, 30, 30,
            # Low risk
            28, 25, 24, 22, 20, 18, 28, 15, 12, 14, 16, 13, 15, 17, 10
        ]
    }
    
    df = pd.DataFrame(data)
    
    # Add risk level based on disaster count
    def get_risk_level(count):
        if count >= 50:
            return 'High'
        elif count >= 30:
            return 'Medium'
        else:
            return 'Low'
    
    df['Risk_Level'] = df['Disaster_Count'].apply(get_risk_level)
    
    return df


def get_disaster_insights():
    """
    Get insights text for the sample dashboard.
    
    Returns:
        Dictionary with insights for different visualizations
    """
    return {
        'monthly_trend': (
            "India experiences peak disaster activity during the monsoon season (June-September), "
            "with floods being the most common disaster type. Cyclones occur primarily during "
            "pre-monsoon (April-May) and post-monsoon (October-November) months. This seasonal "
            "pattern highlights the need for enhanced preparedness during high-risk periods."
        ),
        'affected_states': (
            "States like Bihar, Odisha, and Assam face recurring disasters due to geographical "
            "vulnerability—river floods, coastal cyclones, and landslides. These regions require "
            "prioritized aid allocation, infrastructure investment, and community-based disaster "
            "management programs to build long-term resilience."
        ),
        'map_visualization': (
            "The map reveals a clear geographical pattern: coastal states and regions with major "
            "river systems (highlighted in red and orange) experience the highest disaster frequency. "
            "Eastern and northern states face repeated floods and cyclones annually, while western "
            "and southern coastal areas are vulnerable to cyclones. Fair aid distribution must account "
            "for this geographical vulnerability to ensure equitable disaster preparedness and relief."
        ),
        'overall': (
            "India faces approximately 365 disasters annually, affecting millions of people. "
            "Fair and data-driven aid allocation is critical to ensure vulnerable communities "
            "receive timely support based on actual need, not just political or economic factors."
        )
    }


def get_precautions_list():
    """
    Get list of disaster preparedness measures.
    
    Returns:
        List of precaution items with emojis
    """
    return [
        "🚨 **Early Warning Systems** - Install weather monitoring and alert systems for floods, cyclones, and earthquakes",
        "🏘️ **Emergency Shelters** - Establish safe evacuation centers with adequate capacity in disaster-prone areas",
        "🏥 **Medical & Food Stockpiles** - Maintain emergency supplies of medicines, clean water, and nutrition",
        "👥 **Volunteer Training Programs** - Train local community members in first aid, rescue, and relief operations",
        "📢 **Disaster Awareness Campaigns** - Educate communities on evacuation routes, safety protocols, and risk reduction",
        "🏗️ **Infrastructure Resilience** - Build flood-resistant structures, cyclone shelters, and earthquake-proof buildings",
        "📱 **Mobile Alert Systems** - Deploy SMS and app-based notifications for real-time disaster warnings",
        "🌳 **Environmental Protection** - Preserve wetlands, forests, and natural barriers that reduce disaster impact"
    ]


def get_sample_overview():
    """
    Get overview statistics for the sample dashboard.
    
    Returns:
        Dictionary with key metrics
    """
    return {
        'total_disasters_annual': 365,
        'peak_month': 'August',
        'most_affected_state': 'Bihar',
        'people_affected_millions': 38.5,
        'avg_relief_funds_crores': 15000
    }
