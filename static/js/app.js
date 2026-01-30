// Wanderlust - Tourist Itinerary Planner
// Main Application JavaScript

document.addEventListener('DOMContentLoaded', function() {
    initializeDateInputs();
    initializeForm();
    initializeTabs();
});

/**
 * Set minimum date for date inputs to today
 */
function initializeDateInputs() {
    const today = new Date().toISOString().split('T')[0];
    const startDate = document.getElementById('start-date');
    const endDate = document.getElementById('end-date');
    
    if (startDate) {
        startDate.min = today;
        startDate.addEventListener('change', function() {
            endDate.min = this.value;
            if (endDate.value && endDate.value < this.value) {
                endDate.value = this.value;
            }
        });
    }
    
    if (endDate) {
        endDate.min = today;
    }
    
    // Initialize budget field interactions
    const budgetRange = document.getElementById('budget-range');
    const budgetCustom = document.getElementById('budget-custom');
    
    if (budgetRange && budgetCustom) {
        budgetRange.addEventListener('change', function() {
            if (this.value) {
                budgetCustom.value = '';
            }
        });
        
        budgetCustom.addEventListener('input', function() {
            if (this.value) {
                budgetRange.value = '';
            }
        });
    }
}

/**
 * Initialize the main planner form
 */
function initializeForm() {
    const form = document.getElementById('itinerary-form');
    if (!form) return;
    
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const destination = document.getElementById('destination').value;
        const startDate = document.getElementById('start-date').value;
        const endDate = document.getElementById('end-date').value;
        const budgetRange = document.getElementById('budget-range').value;
        const budgetCustom = document.getElementById('budget-custom').value;
        
        // Get selected interests
        const interests = [];
        document.querySelectorAll('input[name="interests"]:checked').forEach(cb => {
            interests.push(cb.value);
        });
        
        // Validate dates
        if (new Date(endDate) < new Date(startDate)) {
            showNotification('End date must be after start date', 'error');
            return;
        }
        
        // Validate budget
        if (!budgetRange && !budgetCustom) {
            showNotification('Please select a budget range or enter a custom budget', 'error');
            return;
        }
        
        // Show loading
        showLoading();
        
        try {
            const response = await fetch('/generate-itinerary', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    destination,
                    start_date: startDate,
                    end_date: endDate,
                    interests,
                    budget_range: budgetRange,
                    budget_custom: budgetCustom ? parseFloat(budgetCustom) : null
                })
            });
            
            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }
            
            displayResults(data);
            
        } catch (error) {
            console.error('Error generating itinerary:', error);
            showNotification('Failed to generate itinerary. Please try again.', 'error');
        } finally {
            hideLoading();
        }
    });
}

/**
 * Initialize tab functionality
 */
function initializeTabs() {
    const tabButtons = document.querySelectorAll('.tab-btn');
    
    tabButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const tabId = this.dataset.tab;
            
            // Update active button
            tabButtons.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            
            // Update active pane
            document.querySelectorAll('.tab-pane').forEach(pane => {
                pane.classList.remove('active');
            });
            document.getElementById(`tab-${tabId}`).classList.add('active');
        });
    });
}

/**
 * Display the results
 */
function displayResults(data) {
    const resultsSection = document.getElementById('results');
    
    // Update trip summary with budget info
    if (data.itinerary && data.itinerary.trip_summary) {
        let summaryText = data.itinerary.trip_summary;
        
        // Add budget info to summary
        const budgetRange = document.getElementById('budget-range').value;
        const budgetCustom = document.getElementById('budget-custom').value;
        
        if (budgetCustom) {
            summaryText += ` | Budget: ₹${budgetCustom}/day`;
        } else if (budgetRange) {
            const budgetLabels = {
                'budget': 'Budget (₹4,000-8,000/day)',
                'moderate': 'Moderate (₹8,000-16,000/day)',
                'comfortable': 'Comfortable (₹16,000-28,000/day)',
                'luxury': 'Luxury (₹28,000+/day)'
            };
            summaryText += ` | ${budgetLabels[budgetRange] || ''}`;
        }
        
        document.getElementById('trip-summary').textContent = summaryText;
    }
    
    // Display itinerary
    displayItinerary(data.itinerary);
    
    // Display attractions
    displayPlaces(data.attractions, 'attractions-container', '🏛️');
    
    // Display restaurants
    displayPlaces(data.restaurants, 'restaurants-container', '🍽️');
    
    // Display events
    displayEvents(data.events);
    
    // Display budget
    if (data.itinerary && data.itinerary.estimated_budget) {
        displayBudget(data.itinerary.estimated_budget);
    }
    
    // Display tips
    if (data.itinerary && data.itinerary.general_tips) {
        displayTips(data.itinerary.general_tips);
    }
    
    // Show results section
    resultsSection.classList.remove('hidden');
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

/**
 * Display the day-by-day itinerary
 */
function displayItinerary(itinerary) {
    const container = document.getElementById('itinerary-container');
    
    if (!itinerary || !itinerary.days || itinerary.days.length === 0) {
        container.innerHTML = '<p class="no-data">No itinerary data available.</p>';
        return;
    }
    
    container.innerHTML = itinerary.days.map(day => `
        <div class="day-card">
            <div class="day-header">
                <h3>Day ${day.day_number} - ${formatDate(day.date)}</h3>
                <span class="day-theme">${day.theme || ''}</span>
            </div>
            <div class="day-activities">
                ${day.activities.map(activity => `
                    <div class="activity-item">
                        <div class="activity-time">${activity.time}</div>
                        <div class="activity-content">
                            <div class="activity-name">${activity.name}</div>
                            <span class="activity-type">${formatActivityType(activity.type)}</span>
                            <p class="activity-description">${activity.description}</p>
                            <div class="activity-meta">
                                ${activity.duration ? `<span>⏱️ ${activity.duration}</span>` : ''}
                            </div>
                            ${activity.tips ? `<div class="activity-tips">💡 ${activity.tips}</div>` : ''}
                        </div>
                    </div>
                `).join('')}
            </div>
        </div>
    `).join('');
}

/**
 * Display places (attractions or restaurants)
 */
function displayPlaces(places, containerId, defaultIcon) {
    const container = document.getElementById(containerId);
    
    if (!places || places.length === 0) {
        container.innerHTML = '<p class="no-data">No data available.</p>';
        return;
    }
    
    container.innerHTML = places.map(place => `
        <div class="place-card">
            <div class="place-image">${defaultIcon}</div>
            <div class="place-info">
                <div class="place-name">${place.name}</div>
                <div class="place-address">${place.address || 'Address not available'}</div>
                <div class="place-rating">
                    <span class="stars">${getStars(place.rating)}</span>
                    <span class="rating-count">(${place.total_ratings || 0} reviews)</span>
                    ${place.price_level ? `<span class="price-level">${'💰'.repeat(place.price_level)}</span>` : ''}
                </div>
            </div>
        </div>
    `).join('');
}

/**
 * Display events
 */
function displayEvents(events) {
    const container = document.getElementById('events-container');
    
    if (!events || events.length === 0) {
        container.innerHTML = '<p class="no-data">No events found for your dates.</p>';
        return;
    }
    
    container.innerHTML = events.map(event => `
        <div class="event-card">
            <div class="event-name">${event.name}</div>
            <div class="event-datetime">📅 ${formatDateTime(event.start_time)}</div>
            ${event.venue ? `<div class="event-venue">📍 ${event.venue.name || event.venue.address || 'Venue TBA'}</div>` : ''}
            <div>
                ${event.category ? `<span class="event-category">${event.category}</span>` : ''}
                ${event.is_free ? `<span class="event-free">FREE</span>` : ''}
            </div>
        </div>
    `).join('');
}

/**
 * Display budget estimate
 */
function displayBudget(budget) {
    const section = document.getElementById('budget-section');
    const content = document.getElementById('budget-content');
    
    if (!budget) {
        section.classList.add('hidden');
        return;
    }
    
    const currency = budget.currency || 'INR';
    const currencySymbol = currency === 'INR' ? '₹' : '$';
    
    content.innerHTML = `
        <div class="budget-item">
            <h4>Estimated Range</h4>
            <div class="amount">${currencySymbol}${formatNumber(budget.low || 0)} - ${currencySymbol}${formatNumber(budget.high || 0)}</div>
        </div>
        ${budget.breakdown ? Object.entries(budget.breakdown).map(([key, value]) => `
            <div class="budget-item">
                <h4>${capitalizeFirst(key)}</h4>
                <div class="amount">${value}</div>
            </div>
        `).join('') : ''}
    `;
    
    section.classList.remove('hidden');
}

/**
 * Display travel tips
 */
function displayTips(tips) {
    const section = document.getElementById('tips-section');
    const list = document.getElementById('tips-list');
    
    if (!tips || tips.length === 0) {
        section.classList.add('hidden');
        return;
    }
    
    list.innerHTML = tips.map(tip => `<li>${tip}</li>`).join('');
    section.classList.remove('hidden');
}

/**
 * Helper Functions
 */

function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}

function showNotification(message, type = 'info') {
    // Simple alert for now - can be enhanced with toast notifications
    alert(message);
}

function formatDate(dateStr) {
    if (!dateStr) return '';
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { 
        weekday: 'long', 
        month: 'long', 
        day: 'numeric' 
    });
}

function formatDateTime(dateTimeStr) {
    if (!dateTimeStr) return 'Date TBA';
    const date = new Date(dateTimeStr);
    return date.toLocaleDateString('en-US', { 
        weekday: 'short',
        month: 'short', 
        day: 'numeric',
        hour: 'numeric',
        minute: '2-digit'
    });
}

function formatActivityType(type) {
    const types = {
        'attraction': '🏛️ Attraction',
        'restaurant': '🍽️ Restaurant',
        'event': '🎭 Event',
        'transport': '🚗 Transport'
    };
    return types[type] || type || 'Activity';
}

function getStars(rating) {
    if (!rating) return '☆☆☆☆☆';
    const fullStars = Math.floor(rating);
    const halfStar = rating % 1 >= 0.5 ? 1 : 0;
    const emptyStars = 5 - fullStars - halfStar;
    return '★'.repeat(fullStars) + (halfStar ? '½' : '') + '☆'.repeat(emptyStars);
}

function capitalizeFirst(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}

function formatNumber(num) {
    // Format number with Indian numbering system (lakhs, crores)
    if (num >= 10000000) {
        return (num / 10000000).toFixed(1) + ' Cr';
    } else if (num >= 100000) {
        return (num / 100000).toFixed(1) + ' L';
    } else if (num >= 1000) {
        return num.toLocaleString('en-IN');
    }
    return num.toString();
}

function scrollToPlanner() {
    document.getElementById('planner').scrollIntoView({ behavior: 'smooth' });
}
