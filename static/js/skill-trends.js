/**
 * SkillZen AI v2.0 - Skill Trends Page Controller
 */

class SkillTrendsPage {
  constructor() {
    this.trends = [];
    this.activeFilter = { type: 'all', value: 'all' };
    this.searchQuery = '';
    this.init();
  }

  async init() {
    await this.loadTrends();
    this.setupFilters();
  }

  async loadTrends() {
    try {
      const data = await window.api.getSkillTrends();
      this.trends = data.trends || [];
      this.renderTrends();
    } catch (_) {
      window.SkillZenUI.toast('Failed to load skill trends', 'error');
    }
  }

  getFilteredTrends() {
    return this.trends.filter((t) => {
      if (this.activeFilter.type === 'status' && t.trend_status !== this.activeFilter.value) {
        return false;
      }
      if (this.activeFilter.type === 'category' && t.category !== this.activeFilter.value) {
        return false;
      }
      if (this.searchQuery && !t.name.toLowerCase().includes(this.searchQuery)) {
        return false;
      }
      return true;
    });
  }

  renderTrends() {
    const container = document.getElementById('trends-grid');
    if (!container) return;
    const { escapeHtml } = window.SkillZenUI;
    const filtered = this.getFilteredTrends();

    if (!filtered.length) {
      container.innerHTML =
        '<div class="glass-card text-center" style="grid-column: 1 / -1;"><p>No matching skills found.</p></div>';
      return;
    }

    container.innerHTML = filtered
      .map(
        (skill) => `
      <div class="trend-item stagger-item" data-skill="${escapeHtml(skill.name)}">
        <div class="trend-header">
          <div class="trend-name">${escapeHtml(skill.name)}</div>
          <span class="trend-badge ${escapeHtml(skill.trend_status)}">${escapeHtml(skill.trend_status)}</span>
        </div>
        <div class="trend-stats">
          <div class="trend-stat">
            <div class="trend-stat-value">${skill.demand_count ?? 0}</div>
            <div class="trend-stat-label">Demand</div>
          </div>
          <div class="trend-stat">
            <div class="trend-stat-value">${skill.student_count ?? 0}</div>
            <div class="trend-stat-label">Students</div>
          </div>
          <div class="trend-stat">
            <div class="trend-stat-value" style="font-size: 1rem; text-transform: capitalize;">${escapeHtml(skill.difficulty_level || 'medium')}</div>
            <div class="trend-stat-label">Difficulty</div>
          </div>
        </div>
        <div class="trend-growth ${skill.growth_rate >= 0 ? 'positive' : 'negative'}">
          <i class="fas fa-arrow-${skill.growth_rate >= 0 ? 'up' : 'down'}"></i>
          ${Math.abs(Number(skill.growth_rate || 0)).toFixed(1)}% growth
        </div>
        ${
          skill.avg_salary_boost > 0
            ? `<div style="margin-top: 0.75rem; padding-top: 0.75rem; border-top: 1px solid var(--glass-border); color: var(--accent-color); font-size: 0.88rem; font-weight: 600;">
                +₹${(skill.avg_salary_boost / 1000).toFixed(0)}k avg stipend/salary boost
              </div>`
            : ''
        }
      </div>
    `
      )
      .join('');

    container.querySelectorAll('.trend-item').forEach((card) => {
      card.addEventListener('click', () => this.showDetails(card.dataset.skill));
    });
  }

  setupFilters() {
    document.querySelectorAll('.filter-btn').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        document.querySelectorAll('.filter-btn').forEach((b) => b.classList.remove('active'));
        e.currentTarget.classList.add('active');

        const status = e.currentTarget.dataset.status;
        const category = e.currentTarget.dataset.category;
        if (status === 'all') {
          this.activeFilter = { type: 'all', value: 'all' };
        } else if (status) {
          this.activeFilter = { type: 'status', value: status };
        } else if (category) {
          this.activeFilter = { type: 'category', value: category };
        }
        this.renderTrends();
      });
    });

    document.getElementById('trend-search-input')?.addEventListener('input', (e) => {
      this.searchQuery = e.target.value.trim().toLowerCase();
      this.renderTrends();
    });
  }

  showDetails(skillName) {
    const skill = this.trends.find((t) => t.name === skillName);
    if (!skill) return;
    const { escapeHtml } = window.SkillZenUI;

    const modal = document.createElement('div');
    modal.className = 'sz-modal-backdrop';
    modal.innerHTML = `
      <div class="sz-modal">
        <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 1.5rem;">
          <div>
            <h2 style="margin-bottom: 0.35rem;">${escapeHtml(skill.name)}</h2>
            <span class="trend-badge ${escapeHtml(skill.trend_status)}">${escapeHtml(skill.trend_status)}</span>
          </div>
          <button type="button" class="btn btn-glass btn-sm" id="close-trend-modal"><i class="fas fa-times"></i></button>
        </div>

        <p style="margin-bottom: 1.5rem;">${escapeHtml(skill.description || 'In-demand industry technology tracked across VTU internship partners.')}</p>

        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-bottom: 1.75rem;">
          <div class="stat-card" style="padding: 1rem;">
            <div class="stat-value" style="font-size: 1.7rem;">${skill.demand_count}</div>
            <div class="stat-label">Demand</div>
          </div>
          <div class="stat-card" style="padding: 1rem;">
            <div class="stat-value" style="font-size: 1.7rem;">${Number(skill.growth_rate || 0).toFixed(1)}%</div>
            <div class="stat-label">Growth</div>
          </div>
          <div class="stat-card" style="padding: 1rem;">
            <div class="stat-value" style="font-size: 1.35rem; text-transform: capitalize;">${escapeHtml(skill.difficulty_level || 'medium')}</div>
            <div class="stat-label">Difficulty</div>
          </div>
        </div>

        <div style="text-align: center;">
          <a href="/learning-paths?skill=${encodeURIComponent(skill.name)}" class="btn btn-primary">
            <i class="fas fa-graduation-cap"></i> Explore Learning Path
          </a>
        </div>
      </div>
    `;
    document.body.appendChild(modal);
    modal.addEventListener('click', (e) => {
      if (e.target === modal || e.target.closest('#close-trend-modal')) modal.remove();
    });
  }
}

document.addEventListener('DOMContentLoaded', () => {
  if (document.getElementById('trends-grid')) {
    window.skillTrendsPage = new SkillTrendsPage();
  }
});
