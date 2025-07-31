
// Advanced AI functionality for business intelligence
class AdvancedAI {
    constructor() {
        this.conversation_id = 'dashboard_' + Date.now();
        this.isLoading = false;
        this.init();
    }
    
    init() {
        // Initialize AI features when page loads
        this.loadBusinessIntelligence();
        this.setupEventListeners();
    }
    
    setupEventListeners() {
        // AI chat input
        const chatInput = document.getElementById('aiChatInput');
        if (chatInput) {
            chatInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.sendMessage();
                }
            });
        }
    }
    
    async loadBusinessIntelligence() {
        try {
            // Load comprehensive AI analysis
            const response = await fetch('/api/ai/business-intelligence-dashboard');
            const data = await response.json();
            
            if (data.success) {
                this.updateDashboard(data.dashboard);
            } else {
                this.showError('Failed to load AI insights');
            }
        } catch (error) {
            console.error('Error loading business intelligence:', error);
            this.showError('Error loading AI insights');
        }
    }
    
    updateDashboard(dashboard) {
        // Update strategic insights
        this.updateStrategicInsights(dashboard.business_intelligence);
        
        // Update predictive analytics
        this.updatePredictiveAnalytics(dashboard.business_intelligence);
        
        // Update market opportunities
        this.updateMarketOpportunities(dashboard.business_intelligence);
        
        // Update risk assessment
        this.updateRiskAssessment(dashboard.business_intelligence);
        
        // Update operational insights
        this.updateOperationalInsights(dashboard.business_intelligence);
    }
    
    updateStrategicInsights(intelligence) {
        const container = document.getElementById('aiStrategicInsights');
        if (!container || !intelligence.strategic_recommendations) return;
        
        const recommendations = intelligence.strategic_recommendations;
        const html = `
            <div class="ai-insights">
                <div class="mb-2">
                    <strong class="text-primary">Immediate Actions:</strong>
                    <ul class="small mt-1">
                        ${recommendations.immediate_actions?.map(action => `<li>${action}</li>`).join('') || '<li>No immediate actions required</li>'}
                    </ul>
                </div>
                <div class="mb-2">
                    <strong class="text-success">Monthly Objectives:</strong>
                    <ul class="small mt-1">
                        ${recommendations.monthly_objectives?.map(obj => `<li>${obj}</li>`).join('') || '<li>Building foundation</li>'}
                    </ul>
                </div>
            </div>
        `;
        container.innerHTML = html;
    }
    
    updatePredictiveAnalytics(intelligence) {
        const container = document.getElementById('aiPredictiveAnalytics');
        if (!container || !intelligence.predictive_analytics) return;
        
        const analytics = intelligence.predictive_analytics;
        const html = `
            <div class="ai-predictions">
                <div class="mb-2">
                    <small class="text-muted">Next Quarter Forecast:</small>
                    <div class="fw-bold">${analytics.growth_forecast?.next_quarter_prediction || 'Developing baseline'}</div>
                </div>
                <div class="mb-2">
                    <small class="text-muted">Annual Projection:</small>
                    <div class="fw-bold text-success">${analytics.growth_forecast?.annual_projection || 'Building projections'}</div>
                </div>
                <div class="mb-2">
                    <small class="text-muted">Confidence Level:</small>
                    <div class="fw-bold">${analytics.growth_forecast?.confidence_levels || 'Building data'}</div>
                </div>
            </div>
        `;
        container.innerHTML = html;
    }
    
    updateMarketOpportunities(intelligence) {
        const container = document.getElementById('aiMarketOpportunities');
        if (!container || !intelligence.optimization_opportunities) return;
        
        const opportunities = intelligence.optimization_opportunities;
        const html = `
            <div class="ai-opportunities">
                <div class="mb-2">
                    <strong class="text-warning small">Revenue Opportunities:</strong>
                    <ul class="small mt-1">
                        ${opportunities.revenue_optimization?.quick_wins?.slice(0, 2).map(win => `<li>${win}</li>`).join('') || '<li>Analyzing opportunities</li>'}
                    </ul>
                </div>
                <div class="mb-2">
                    <strong class="text-info small">Cost Savings:</strong>
                    <ul class="small mt-1">
                        ${opportunities.cost_optimization?.immediate_savings?.slice(0, 2).map(saving => `<li>${saving}</li>`).join('') || '<li>Identifying savings</li>'}
                    </ul>
                </div>
            </div>
        `;
        container.innerHTML = html;
    }
    
    updateRiskAssessment(intelligence) {
        const container = document.getElementById('aiRiskAssessment');
        if (!container || !intelligence.predictive_analytics) return;
        
        const risks = intelligence.predictive_analytics.risk_assessment;
        const html = `
            <div class="ai-risks">
                <div class="mb-2">
                    <strong class="text-danger small">Business Risks:</strong>
                    <ul class="small mt-1">
                        ${risks?.business_risks?.slice(0, 2).map(risk => `<li>${risk}</li>`).join('') || '<li>No significant risks identified</li>'}
                    </ul>
                </div>
                <div class="mb-2">
                    <strong class="text-warning small">Mitigation:</strong>
                    <ul class="small mt-1">
                        ${risks?.mitigation_strategies?.slice(0, 2).map(strategy => `<li>${strategy}</li>`).join('') || '<li>Monitoring for risks</li>'}
                    </ul>
                </div>
            </div>
        `;
        container.innerHTML = html;
    }
    
    updateOperationalInsights(intelligence) {
        const container = document.getElementById('aiOperationalInsights');
        if (!container || !intelligence.operational_intelligence) return;
        
        const operational = intelligence.operational_intelligence;
        const html = `
            <div class="ai-operational">
                <div class="mb-2">
                    <small class="text-muted">Productivity Score:</small>
                    <div class="fw-bold">${operational.efficiency_analysis?.productivity_score || 'Calculating'}</div>
                </div>
                <div class="mb-2">
                    <strong class="text-info small">Improvements:</strong>
                    <ul class="small mt-1">
                        ${operational.process_optimization?.workflow_improvements?.slice(0, 2).map(improvement => `<li>${improvement}</li>`).join('') || '<li>Analyzing operations</li>'}
                    </ul>
                </div>
            </div>
        `;
        container.innerHTML = html;
    }
    
    async sendMessage() {
        const input = document.getElementById('aiChatInput');
        const message = input.value.trim();
        
        if (!message || this.isLoading) return;
        
        this.isLoading = true;
        input.value = '';
        
        // Add user message to chat
        this.addMessageToChat('user', message);
        
        try {
            const response = await fetch('/api/ai/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    conversation_id: this.conversation_id,
                    context: {
                        source: 'dashboard',
                        timestamp: new Date().toISOString()
                    }
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.addMessageToChat('ai', data.response.response);
            } else {
                this.addMessageToChat('ai', 'Sorry, I encountered an error. Please try again.');
            }
        } catch (error) {
            console.error('Error sending message:', error);
            this.addMessageToChat('ai', 'Sorry, I encountered an error. Please try again.');
        } finally {
            this.isLoading = false;
        }
    }
    
    addMessageToChat(sender, message) {
        const chatHistory = document.getElementById('aiChatHistory');
        if (!chatHistory) return;
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `mb-2 ${sender === 'user' ? 'text-end' : 'text-start'}`;
        
        const bubble = document.createElement('div');
        bubble.className = `d-inline-block p-2 rounded ${sender === 'user' ? 'bg-primary text-white' : 'bg-light'}`;
        bubble.style.maxWidth = '80%';
        
        if (sender === 'ai') {
            bubble.innerHTML = `<i class="fas fa-robot me-1"></i>${message}`;
        } else {
            bubble.textContent = message;
        }
        
        messageDiv.appendChild(bubble);
        chatHistory.appendChild(messageDiv);
        
        // Scroll to bottom
        chatHistory.scrollTop = chatHistory.scrollHeight;
        
        // Clear placeholder if this is first message
        if (chatHistory.children.length === 2) {
            const placeholder = chatHistory.querySelector('.text-muted.text-center');
            if (placeholder) placeholder.remove();
        }
    }
    
    async refreshAnalysis() {
        // Show loading state
        const containers = [
            'aiStrategicInsights',
            'aiPredictiveAnalytics',
            'aiMarketOpportunities',
            'aiRiskAssessment',
            'aiOperationalInsights'
        ];
        
        containers.forEach(id => {
            const container = document.getElementById(id);
            if (container) {
                container.innerHTML = '<div class="d-flex justify-content-center"><div class="spinner-border spinner-border-sm" role="status"></div></div>';
            }
        });
        
        // Reload business intelligence
        await this.loadBusinessIntelligence();
        
        // Show success message
        this.showToast('AI analysis refreshed successfully', 'success');
    }
    
    showError(message) {
        this.showToast(message, 'error');
    }
    
    showToast(message, type = 'info') {
        // Create and show toast notification
        const toast = document.createElement('div');
        toast.className = `toast align-items-center text-white bg-${type === 'error' ? 'danger' : type === 'success' ? 'success' : 'info'} border-0`;
        toast.setAttribute('role', 'alert');
        toast.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        `;
        
        // Add to page and show
        document.body.appendChild(toast);
        const bsToast = new bootstrap.Toast(toast);
        bsToast.show();
        
        // Remove after hidden
        toast.addEventListener('hidden.bs.toast', () => {
            toast.remove();
        });
    }
}

// Global functions for HTML onclick handlers
function sendAIMessage() {
    if (window.advancedAI) {
        window.advancedAI.sendMessage();
    }
}

function refreshAIAnalysis() {
    if (window.advancedAI) {
        window.advancedAI.refreshAnalysis();
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    window.advancedAI = new AdvancedAI();
});
