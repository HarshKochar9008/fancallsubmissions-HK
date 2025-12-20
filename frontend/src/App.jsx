import React, { useState, useEffect } from 'react'
import './App.css'
import logo from './assets/logo1.png'
import fanboyLogo from './assets/Fanboy.png'
import avatar44 from './assets/Asset 44.png'
import avatar45 from './assets/Asset 45.png'
import avatar46 from './assets/Asset 46.png'
import avatar47 from './assets/Asset 47.png'
import avatar48 from './assets/Asset 48.png'
import avatar49 from './assets/Asset 49.png'
import avatar50 from './assets/Asset 50.png'
import avatar51 from './assets/Asset 51.png'
import avatar52 from './assets/Asset 52.png'
import avatar53 from './assets/Asset 53.png'
import { 
  User, RefreshCw, MapPin, Wallet, Target, AlertTriangle, Sparkles, 
  Folder, Plus, Search, Lightbulb, IndianRupee, Mic, Video, Phone, 
  Star, Instagram, CheckCircle, Building, Map, Check, ChevronDown, 
  X, Filter, ArrowUpDown, SlidersHorizontal, Youtube, Twitter, 
  Facebook, Linkedin, Music, Clock, Calendar
} from 'lucide-react'

function App() {
  const [fanId, setFanId] = useState(1)
  const [recommendations, setRecommendations] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [fanInfo, setFanInfo] = useState(null)
  const [categories, setCategories] = useState([])
  const [selectedCategory, setSelectedCategory] = useState(null)
  const [categoryCreators, setCategoryCreators] = useState([])
  const [showAddCreator, setShowAddCreator] = useState(false)
  const [activeTab, setActiveTab] = useState('recommendations')
  const [isInitialLoading, setIsInitialLoading] = useState(true)
  const [isDropdownOpen, setIsDropdownOpen] = useState(false)
  const [categorySearchQuery, setCategorySearchQuery] = useState('')
  const [creatorSearchQuery, setCreatorSearchQuery] = useState('')
  const [sortBy, setSortBy] = useState('name') // name, price_low, price_high
  const [priceFilter, setPriceFilter] = useState({ min: '', max: '' })
  const [loadingCreators, setLoadingCreators] = useState(false)
  const [bookingHistory, setBookingHistory] = useState([])
  const [loadingBookings, setLoadingBookings] = useState(false) 

  useEffect(() => {
    // Initial loading screen animation
    const timer = setTimeout(() => {
      setIsInitialLoading(false)
    }, 2500) // Show loading screen for 2.5 seconds

    fetchFanInfo()
    fetchRecommendations()
    fetchCategories()
    fetchBookingHistory()

    return () => clearTimeout(timer)
  }, [fanId])

  useEffect(() => {
    if (selectedCategory) {
      fetchCreatorsByCategory(selectedCategory)
    }
  }, [selectedCategory])

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (isDropdownOpen && !event.target.closest('.dropdown-container')) {
        setIsDropdownOpen(false)
      }
    }

    if (isDropdownOpen) {
      document.addEventListener('mousedown', handleClickOutside)
      return () => document.removeEventListener('mousedown', handleClickOutside)
    }
  }, [isDropdownOpen])
  
  const fetchFanInfo = async () => {
    try {
      const response = await fetch(`http://localhost:5000/api/fan/${fanId}`)
      const data = await response.json()
      if (data.success) {
        setFanInfo(data.fan)
      }
    } catch (err) {
      console.error('Error fetching fan info:', err)
    }
  }

  const fetchRecommendations = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await fetch(`http://localhost:5000/api/recommendations/${fanId}?limit=10`)
      const data = await response.json()
      if (data.success) {
        setRecommendations(data.recommendations)
      } else {
        setError(data.error || 'Failed to fetch recommendations')
      }
    } catch (err) {
      setError('Failed to connect to API. Make sure the backend is running on port 5000.')
    } finally {
      setLoading(false)
    }
  }

  const handleFanIdChange = (e) => {
    const newId = parseInt(e.target.value) || 1
    setFanId(newId)
  }

  const fetchCategories = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/categories')
      const data = await response.json()
      if (data.success) {
        setCategories(data.categories)
      }
    } catch (err) {
      console.error('Error fetching categories:', err)
    }
  }

  const fetchCreatorsByCategory = async (categoryId) => {
    setLoadingCreators(true)
    try {
      const response = await fetch(`http://localhost:5000/api/categories/${categoryId}/creators`)
      const data = await response.json()
      if (data.success) {
        setCategoryCreators(data.creators)
      }
    } catch (err) {
      console.error('Error fetching category creators:', err)
    } finally {
      setLoadingCreators(false)
    }
  }

  const fetchBookingHistory = async () => {
    setLoadingBookings(true)
    try {
      const response = await fetch(`http://localhost:5000/api/fan/${fanId}/bookings`)
      const data = await response.json()
      if (data.success) {
        setBookingHistory(data.bookings)
      }
    } catch (err) {
      console.error('Error fetching booking history:', err)
    } finally {
      setLoadingBookings(false)
    }
  }

  const handleCategorySelect = (categoryId) => {
    setSelectedCategory(categoryId)
    setIsDropdownOpen(false)
    setCategorySearchQuery('')
    setCreatorSearchQuery('')
  }

  const clearFilters = () => {
    setSelectedCategory(null)
    setCategorySearchQuery('')
    setCreatorSearchQuery('')
    setSortBy('name')
    setPriceFilter({ min: '', max: '' })
    setCategoryCreators([])
  }

  const filteredAndSortedCreators = () => {
    let filtered = [...categoryCreators]

    // Search filter
    if (creatorSearchQuery.trim()) {
      const query = creatorSearchQuery.toLowerCase()
      filtered = filtered.filter(creator => 
        creator.name?.toLowerCase().includes(query) ||
        creator.instagram_handle?.toLowerCase().includes(query) ||
        creator.city?.toLowerCase().includes(query) ||
        creator.state?.toLowerCase().includes(query)
      )
    }

    // Price filter
    if (priceFilter.min || priceFilter.max) {
      filtered = filtered.filter(creator => {
        const audioPrice = creator.audio_price || 0
        const videoPrice = creator.video_price || 0
        const minPrice = Math.min(audioPrice, videoPrice)
        const maxPrice = Math.max(audioPrice, videoPrice)
        
        if (priceFilter.min && maxPrice < parseFloat(priceFilter.min)) return false
        if (priceFilter.max && minPrice > parseFloat(priceFilter.max)) return false
        return true
      })
    }

    // Sort
    filtered.sort((a, b) => {
      switch (sortBy) {
        case 'name':
          return (a.name || '').localeCompare(b.name || '')
        case 'price_low':
          const aMinPrice = Math.min(a.audio_price || Infinity, a.video_price || Infinity)
          const bMinPrice = Math.min(b.audio_price || Infinity, b.video_price || Infinity)
          return aMinPrice - bMinPrice
        case 'price_high':
          const aMaxPrice = Math.max(a.audio_price || 0, a.video_price || 0)
          const bMaxPrice = Math.max(b.audio_price || 0, b.video_price || 0)
          return bMaxPrice - aMaxPrice
        default:
          return 0
      }
    })

    return filtered
  }

  const filteredCategories = categories.filter(cat => 
    cat.name?.toLowerCase().includes(categorySearchQuery.toLowerCase())
  )

  const getScoreColor = (score) => {
    if (score >= 70) return 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)'
    if (score >= 50) return 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)'
    if (score >= 30) return 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)'
    return 'linear-gradient(135deg, #6b7280 0%, #4b5563 100%)'
  }

  const getScoreLabel = (score) => {
    if (score >= 70) return 'Excellent Match'
    if (score >= 50) return 'Great Match'
    if (score >= 30) return 'Good Match'
    return 'Fair Match'
  }

  // Avatar images array
  const avatarImages = [
    avatar44, avatar45, avatar46, avatar47, avatar48,
    avatar49, avatar50, avatar51, avatar52, avatar53
  ]

  // Get avatar image based on ID (cycles through available avatars)
  const getAvatarImage = (id) => {
    return avatarImages[id % avatarImages.length]
  }

  const handleBookCall = async (creatorId) => {
    try {
      // Get creator details to determine call type (default to Video)
      const creator = categoryCreators.find(c => c.id === creatorId) || 
                     recommendations.find(r => r.creator_id === creatorId)
      
      // Determine call type - prefer video if available, else audio, default to Video
      let callType = 'Video'
      if (creator) {
        if (creator.video_price && creator.video_price > 0) {
          callType = 'Video'
        } else if (creator.audio_price && creator.audio_price > 0) {
          callType = 'Audio'
        }
      }
      
      const response = await fetch('http://localhost:5000/api/bookings', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          fan_id: fanId,
          creator_id: creatorId,
          call_type: callType,
          duration_seconds: 0 // Will be updated after call completion
        })
      })
      
      const data = await response.json()
      
      if (data.success) {
        // Refresh booking history
        fetchBookingHistory()
        // Show success message and open fancall.in in new tab
        setTimeout(() => {
          window.open('https://www.fancall.in/', '_blank')
        }, 100)
      } else {
        alert(`Error: ${data.error || 'Failed to create booking'}`)
      }
    } catch (err) {
      console.error('Error creating booking:', err)
      alert('Failed to create booking. Please try again.')
    }
  }

  // Show loading screen on initial load
  if (isInitialLoading) {
    return (
      <div className="loading-screen">
        <div className="loading-logo-container">
          <img src={logo} alt="FanBoy" className="loading-logo" />
        </div>
      </div>
    )
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <img src={logo} alt="FanBoy" className="logo" />
          <div className="header-text">
            <h1>FanBoy</h1>
            <p className="header-subtitle">Smart Creator Recommendations</p>
          </div>
        </div>
      </header>

      <main className="main">
        <div className="sidebar">
          <div className="sidebar-section">
            <h3 className="sidebar-title">User Selection</h3>
            <div className="control-group">
              <label htmlFor="fanId" className="control-label">
                <User className="label-icon" size={16} />
                Select Fan ID
              </label>
              <div className="input-group">
                <input
                  id="fanId"
                  type="number"
                  min="1"
                  max="8"
                  value={fanId}
                  onChange={handleFanIdChange}
                  className="input"
                  placeholder="Enter Fan ID"
                />
                <button 
                  onClick={fetchRecommendations} 
                  disabled={loading}
                  className="btn-refresh"
                  aria-label="Refresh recommendations"
                  title="Refresh recommendations"
                >
                  {loading ? <RefreshCw className="spinner-icon" size={20} /> : <RefreshCw size={20} />}
                </button>
              </div>
            </div>
          </div>

          {fanInfo && (
            <div className="fan-card">
              <div className="fan-card-header">
                <div className="fan-avatar">
                  <img src={getAvatarImage(fanId)} alt={fanInfo.name} className="avatar-image" />
                </div>
                <div className="fan-header">
                  <h2 className="fan-name">{fanInfo.name}</h2>
                  <div className="fan-location">
                    <MapPin className="location-icon" size={14} />
                    {fanInfo.city}, {fanInfo.state}
                  </div>
                </div>
              </div>
              
              <div className="fan-wallet">
                <Wallet className="wallet-icon" size={24} />
                <div className="wallet-info">
                  <span className="wallet-label">Wallet Balance</span>
                  <span className="wallet-amount">₹{fanInfo.wallet_balance?.toFixed(2) || '0.00'}</span>
                </div>
              </div>

              {fanInfo.categories && fanInfo.categories.length > 0 && (
                <div className="fan-interests">
                  <div className="interests-label">
                    <Target className="interests-icon" size={14} />
                    Interests
                  </div>
                  <div className="interests-list">
                    {fanInfo.categories.map(cat => (
                      <span key={cat.id} className="interest-tag">{cat.name}</span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="content">
          {error && (
            <div className="alert alert-error">
              <AlertTriangle className="alert-icon" size={24} />
              <div>
                <strong>Error</strong>
                <p>{error}</p>
              </div>
            </div>
          )}

          {/* Tab Navigation */}
          <div className="tabs">
            <button 
              className={`tab ${activeTab === 'recommendations' ? 'active' : ''}`}
              onClick={() => setActiveTab('recommendations')}
            >
              <Sparkles className="tab-icon" size={18} />
              Recommendations
            </button>
            <button 
              className={`tab ${activeTab === 'categories' ? 'active' : ''}`}
              onClick={() => setActiveTab('categories')}
            >
              <Folder className="tab-icon" size={18} />
              Categories
            </button>
            <button 
              className={`tab ${activeTab === 'add-creator' ? 'active' : ''}`}
              onClick={() => setActiveTab('add-creator')}
            >
              <Plus className="tab-icon" size={18} />
              Add Creator
            </button>
            <button 
              className={`tab ${activeTab === 'bookings' ? 'active' : ''}`}
              onClick={() => {
                setActiveTab('bookings')
                fetchBookingHistory()
              }}
            >
              <Clock className="tab-icon" size={18} />
              Booking History
            </button>
          </div>

          {loading && (
            <div className="loading-state">
              <div className="loader-container">
                <div className="loader"></div>
              </div>
              <h3 className="loading-title">Finding Perfect Matches...</h3>
              <p className="loading-text">Our AI is analyzing your preferences</p>
            </div>
          )}

          {/* Recommendations Tab */}
          {!loading && !error && activeTab === 'recommendations' && (
            <div className="recommendations-section">
              <div className="section-header">
                <div className="section-title-group">
                  <h2 className="section-title">
                    <Sparkles className="title-icon" size={32} />
                    Recommended Creators
                  </h2>
                  <p className="section-subtitle">Personalized just for you</p>
                </div>
                <div className="recommendations-badge">
                  <span className="badge-number">{recommendations.length}</span>
                  <span className="badge-label">matches</span>
                </div>
              </div>
              
              {recommendations.length === 0 ? (
                <div className="empty-state">
                  <Search className="empty-icon" size={64} />
                  <h3>No recommendations found</h3>
                  <p>Try selecting a different fan ID or check back later</p>
                </div>
              ) : (
                <div className="recommendations-grid">
                  {recommendations.map((rec, index) => (
                    <div key={rec.creator_id} className="creator-card" style={{ animationDelay: `${index * 0.1}s` }}>
                      <div className="creator-card-header">
                        <div className="creator-avatar">
                          <img src={getAvatarImage(rec.creator_id)} alt={rec.name} className="avatar-image" />
                        </div>
                        <div className="creator-info">
                          <h3 className="creator-name">{rec.name}</h3>
                          <div className="creator-location">
                            <MapPin className="location-icon" size={14} />
                            {rec.city || 'N/A'}, {rec.state || 'N/A'}
                          </div>
                        </div>
                        <div className="score-badge" style={{ background: getScoreColor(rec.score) }}>
                          <div className="score-value">{rec.score.toFixed(1)}</div>
                          <div className="score-label">{getScoreLabel(rec.score)}</div>
                        </div>
                      </div>

                      {rec.reasons && rec.reasons.length > 0 && (
                        <div className="creator-reasons">
                          <div className="reasons-header">
                            <Lightbulb className="reasons-icon" size={14} />
                            Why we recommend:
                          </div>
                          <div className="reasons-list">
                            {rec.reasons.map((reason, i) => (
                              <div key={i} className="reason-item">
                                <span className="reason-bullet">✓</span>
                                {reason}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      <div className="creator-pricing">
                        <div className="pricing-header">
                          <IndianRupee className="pricing-icon" size={14} />
                          Call Rates
                        </div>
                        <div className="pricing-grid">
                          <div className="pricing-item">
                            <div className="pricing-type">
                              <Mic className="pricing-icon-small" size={12} />
                              Audio
                            </div>
                            <div className="pricing-value">₹{rec.audio_price?.toFixed(2) || '0.00'}/min</div>
                          </div>
                          <div className="pricing-item">
                            <div className="pricing-type">
                              <Video className="pricing-icon-small" size={12} />
                              Video
                            </div>
                            <div className="pricing-value">₹{rec.video_price?.toFixed(2) || '0.00'}/min</div>
                          </div>
                        </div>
                      </div>

                      {(rec.total_calls > 0 || rec.total_favorites > 0) && (
                        <div className="creator-stats">
                          {rec.total_calls > 0 && (
                            <div className="stat-item">
                              <Phone className="stat-icon" size={20} />
                              <div className="stat-content">
                                <span className="stat-value">{rec.total_calls}</span>
                                <span className="stat-label">Total Calls</span>
                              </div>
                            </div>
                          )}
                          {rec.total_favorites > 0 && (
                            <div className="stat-item">
                              <Star className="stat-icon" size={20} />
                              <div className="stat-content">
                                <span className="stat-value">{rec.total_favorites}</span>
                                <span className="stat-label">Favorites</span>
                              </div>
                            </div>
                          )}
                        </div>
                      )}

                      <button onClick={() => handleBookCall(rec.creator_id)} className="btn-book">
                        <Phone className="btn-icon" size={18} />
                        Book a Call
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Categories Tab */}
          {activeTab === 'categories' && (
            <div className="categories-section">
              <div className="section-header">
                <div className="section-title-group">
                  <h2 className="section-title">
                    <Folder className="title-icon" size={32} />
                    Browse by Category
                  </h2>
                  <p className="section-subtitle">Discover creators in your favorite categories</p>
                </div>
              </div>

              {/* Category Dropdown */}
              <div className="category-selector-wrapper">
                <div className="dropdown-container">
                  <button
                    className="dropdown-button"
                    onClick={() => setIsDropdownOpen(!isDropdownOpen)}
                  >
                    <div className="dropdown-button-content">
                      <Target className="dropdown-icon" size={18} />
                      <span className="dropdown-text">
                        {selectedCategory 
                          ? categories.find(c => c.id === selectedCategory)?.name 
                          : 'Select a category'}
                      </span>
                    </div>
                    <ChevronDown className={`dropdown-chevron ${isDropdownOpen ? 'open' : ''}`} size={20} />
                  </button>

                  {isDropdownOpen && (
                    <div className="dropdown-menu">
                      <div className="dropdown-search">
                        <Search className="search-icon" size={18} />
                        <input
                          type="text"
                          placeholder="Search categories..."
                          value={categorySearchQuery}
                          onChange={(e) => setCategorySearchQuery(e.target.value)}
                          className="dropdown-search-input"
                          autoFocus
                        />
                        {categorySearchQuery && (
                          <button
                            className="clear-search"
                            onClick={() => setCategorySearchQuery('')}
                          >
                            <X size={16} />
                          </button>
                        )}
                      </div>
                      <div className="dropdown-list">
                        {filteredCategories.length > 0 ? (
                          filteredCategories.map(category => (
                            <button
                              key={category.id}
                              className={`dropdown-item ${selectedCategory === category.id ? 'selected' : ''}`}
                              onClick={() => handleCategorySelect(category.id)}
                            >
                              <Target className="dropdown-item-icon" size={16} />
                              <span>{category.name}</span>
                              {selectedCategory === category.id && (
                                <Check className="check-icon" size={16} />
                              )}
                            </button>
                          ))
                        ) : (
                          <div className="dropdown-empty">
                            <Search className="empty-icon" size={24} />
                            <p>No categories found</p>
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </div>

                {selectedCategory && (
                  <button className="btn-clear-filters" onClick={clearFilters}>
                    <X size={16} />
                    Clear Filters
                  </button>
                )}
              </div>

              {/* Filters and Sort */}
              {selectedCategory && (
                <div className="filters-section">
                  <div className="filter-group">
                    <label className="filter-label">
                      <Search className="filter-icon" size={16} />
                      Search Creators
                    </label>
                    <div className="search-input-wrapper">
                      <Search className="search-input-icon" size={18} />
                      <input
                        type="text"
                        placeholder="Search by name, handle, location..."
                        value={creatorSearchQuery}
                        onChange={(e) => setCreatorSearchQuery(e.target.value)}
                        className="filter-search-input"
                      />
                      {creatorSearchQuery && (
                        <button
                          className="clear-search-btn"
                          onClick={() => setCreatorSearchQuery('')}
                        >
                          <X size={16} />
                        </button>
                      )}
                    </div>
                  </div>

                  <div className="filter-group">
                    <label className="filter-label">
                      <SlidersHorizontal className="filter-icon" size={16} />
                      Price Range (₹/min)
                    </label>
                    <div className="price-filter-inputs">
                      <input
                        type="number"
                        placeholder="Min"
                        value={priceFilter.min}
                        onChange={(e) => setPriceFilter({ ...priceFilter, min: e.target.value })}
                        className="price-input"
                        min="0"
                        step="0.01"
                      />
                      <span className="price-separator">-</span>
                      <input
                        type="number"
                        placeholder="Max"
                        value={priceFilter.max}
                        onChange={(e) => setPriceFilter({ ...priceFilter, max: e.target.value })}
                        className="price-input"
                        min="0"
                        step="0.01"
                      />
                    </div>
                  </div>

                  <div className="filter-group">
                    <label className="filter-label">
                      <ArrowUpDown className="filter-icon" size={16} />
                      Sort By
                    </label>
                    <select
                      value={sortBy}
                      onChange={(e) => setSortBy(e.target.value)}
                      className="sort-select"
                    >
                      <option value="name">Name (A-Z)</option>
                      <option value="price_low">Price: Low to High</option>
                      <option value="price_high">Price: High to Low</option>
                    </select>
                  </div>
                </div>
              )}

              {selectedCategory && (
                <div className="category-creators-section">
                  <div className="category-creators-header">
                    <h3 className="category-creators-title">
                      Creators in "{categories.find(c => c.id === selectedCategory)?.name}"
                      {filteredAndSortedCreators().length !== categoryCreators.length && (
                        <span className="filtered-count">
                          ({filteredAndSortedCreators().length} of {categoryCreators.length})
                        </span>
                      )}
                    </h3>
                  </div>

                  {loadingCreators ? (
                    <div className="loading-state">
                      <div className="loader-container">
                        <div className="loader"></div>
                      </div>
                      <h3 className="loading-title">Loading creators...</h3>
                    </div>
                  ) : filteredAndSortedCreators().length === 0 ? (
                    <div className="empty-state">
                      <User className="empty-icon" size={64} />
                      <h3>No creators found</h3>
                      <p>
                        {categoryCreators.length === 0 
                          ? 'No creators in this category yet'
                          : 'No creators match your filters. Try adjusting your search or filters.'}
                      </p>
                    </div>
                  ) : (
                    <div className="recommendations-grid">
                      {filteredAndSortedCreators().map((creator, index) => (
                        <div key={creator.id} className="creator-card" style={{ animationDelay: `${index * 0.1}s` }}>
                          <div className="creator-card-header">
                            <div className="creator-avatar">
                              <img src={getAvatarImage(creator.id)} alt={creator.name} className="avatar-image" />
                            </div>
                            <div className="creator-info">
                              <h3 className="creator-name">{creator.name}</h3>
                              <div className="creator-location">
                                <MapPin className="location-icon" size={14} />
                                {creator.city || 'N/A'}, {creator.state || 'N/A'}
                              </div>
                              {creator.instagram_handle && (
                                <div className="creator-instagram">
                                  <Instagram className="instagram-icon" size={14} />
                                  @{creator.instagram_handle}
                                </div>
                              )}
                            </div>
                          </div>

                          <div className="creator-pricing">
                            <div className="pricing-header">
                              <IndianRupee className="pricing-icon" size={14} />
                              Call Rates
                            </div>
                            <div className="pricing-grid">
                              <div className="pricing-item">
                                <div className="pricing-type">
                                  <Mic className="pricing-icon-small" size={12} />
                                  Audio
                                </div>
                                <div className="pricing-value">₹{creator.audio_price?.toFixed(2) || '0.00'}/min</div>
                              </div>
                              <div className="pricing-item">
                                <div className="pricing-type">
                                  <Video className="pricing-icon-small" size={12} />
                                  Video
                                </div>
                                <div className="pricing-value">₹{creator.video_price?.toFixed(2) || '0.00'}/min</div>
                              </div>
                            </div>
                          </div>

                          <button onClick={() => handleBookCall(creator.id)} className="btn-book">
                            <Phone className="btn-icon" size={18} />
                            Book a Call
                          </button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          )}

          {/* Add Creator Tab */}
          {activeTab === 'add-creator' && (
            <AddCreatorForm categories={categories} onSuccess={() => {
              setActiveTab('categories')
              fetchCategories()
            }} />
          )}

          {/* Booking History Tab */}
          {activeTab === 'bookings' && (
            <div className="booking-history-section">
              <div className="section-header">
                <div className="section-title-group">
                  <h2 className="section-title">
                    <Clock className="title-icon" size={32} />
                    Booking History
                  </h2>
                  <p className="section-subtitle">Your past and upcoming call bookings</p>
                </div>
                <div className="recommendations-badge">
                  <span className="badge-number">{bookingHistory.length}</span>
                  <span className="badge-label">bookings</span>
                </div>
              </div>

              {loadingBookings ? (
                <div className="loading-state">
                  <div className="loader-container">
                    <div className="loader"></div>
                  </div>
                  <h3 className="loading-title">Loading booking history...</h3>
                </div>
              ) : bookingHistory.length === 0 ? (
                <div className="empty-state">
                  <Phone className="empty-icon" size={64} />
                  <h3>No bookings yet</h3>
                  <p>Start booking calls with creators to see your history here</p>
                </div>
              ) : (
                <div className="booking-history-list">
                  {bookingHistory.map((booking, index) => (
                    <div key={booking.id} className="booking-card" style={{ animationDelay: `${index * 0.05}s` }}>
                      <div className="booking-card-header">
                        <div className="creator-avatar">
                          <img src={getAvatarImage(booking.creator_id)} alt={booking.creator_name} className="avatar-image" />
                        </div>
                        <div className="booking-info">
                          <h3 className="booking-creator-name">{booking.creator_name}</h3>
                          <div className="booking-location">
                            <MapPin className="location-icon" size={14} />
                            {booking.creator_city || 'N/A'}, {booking.creator_state || 'N/A'}
                          </div>
                        </div>
                        <div className="booking-type-badge">
                          {booking.call_type === 'Video' ? (
                            <Video className="booking-type-icon" size={18} />
                          ) : (
                            <Mic className="booking-type-icon" size={18} />
                          )}
                          <span>{booking.call_type}</span>
                        </div>
                      </div>

                      <div className="booking-details">
                        <div className="booking-detail-item">
                          <Calendar className="detail-icon" size={16} />
                          <div className="detail-content">
                            <span className="detail-label">Date & Time</span>
                            <span className="detail-value">
                              {booking.call_datetime 
                                ? new Date(booking.call_datetime).toLocaleString('en-IN', {
                                    year: 'numeric',
                                    month: 'short',
                                    day: 'numeric',
                                    hour: '2-digit',
                                    minute: '2-digit'
                                  })
                                : 'N/A'}
                            </span>
                          </div>
                        </div>
                        
                        {booking.duration_seconds > 0 && (
                          <div className="booking-detail-item">
                            <Clock className="detail-icon" size={16} />
                            <div className="detail-content">
                              <span className="detail-label">Duration</span>
                              <span className="detail-value">
                                {booking.duration_minutes} minutes
                              </span>
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  )
}

// Add Creator Form Component
function AddCreatorForm({ categories, onSuccess }) {
  const [selectedSocialMedia, setSelectedSocialMedia] = useState('')
  const [socialMediaHandle, setSocialMediaHandle] = useState('')
  const [formData, setFormData] = useState({
    name: '',
    audio_price: '',
    video_price: '',
    city: '',
    state: '',
    categories: []
  })
  const [submitting, setSubmitting] = useState(false)
  const [submitError, setSubmitError] = useState(null)
  const [submitSuccess, setSubmitSuccess] = useState(false)
  const [showSuccessModal, setShowSuccessModal] = useState(false)
  
  // Social media options with icons
  const socialMediaOptions = [
    { value: 'instagram', label: 'Instagram', icon: Instagram },
    { value: 'youtube', label: 'YouTube', icon: Youtube },
    { value: 'twitter', label: 'Twitter/X', icon: Twitter },
    { value: 'tiktok', label: 'TikTok', icon: Music },
    { value: 'facebook', label: 'Facebook', icon: Facebook },
    { value: 'linkedin', label: 'LinkedIn', icon: Linkedin }
  ]

  const handleInputChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handleSocialMediaChange = (e) => {
    setSelectedSocialMedia(e.target.value)
    setSocialMediaHandle('') // Clear handle when platform changes
  }

  const handleSocialMediaHandleChange = (e) => {
    setSocialMediaHandle(e.target.value)
  }

  const handleCategoryToggle = (categoryId) => {
    setFormData(prev => ({
      ...prev,
      categories: prev.categories.includes(categoryId)
        ? prev.categories.filter(id => id !== categoryId)
        : [...prev.categories, categoryId]
    }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSubmitting(true)
    setSubmitError(null)
    setSubmitSuccess(false)

    try {
      // Build payload with only the selected social media handle
      const payload = {
        name: formData.name,
        audio_price: parseFloat(formData.audio_price) || 0,
        video_price: parseFloat(formData.video_price) || 0,
        city: formData.city,
        state: formData.state,
        categories: formData.categories
      }
      
      // Add the selected social media handle
      if (selectedSocialMedia && socialMediaHandle) {
        payload[`${selectedSocialMedia}_handle`] = socialMediaHandle
      }

      const response = await fetch('http://localhost:5000/api/creators/add', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      })

      const data = await response.json()
      
      if (data.success) {
        setSubmitSuccess(true)
        setShowSuccessModal(true)
        setFormData({
          name: '',
          audio_price: '',
          video_price: '',
          city: '',
          state: '',
          categories: []
        })
        setSelectedSocialMedia('')
        setSocialMediaHandle('')
      } else {
        setSubmitError(data.error || 'Failed to add creator')
      }
    } catch (err) {
      setSubmitError('Failed to connect to API. Make sure the backend is running.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="add-creator-section">
      <div className="section-header">
        <div className="section-title-group">
          <h2 className="section-title">
            <Plus className="title-icon" size={32} />
            Add Creator
          </h2>
          <p className="section-subtitle">Add a new creator to the platform</p>
        </div>
      </div>

      {submitSuccess && (
        <div className="alert alert-success">
          <CheckCircle className="alert-icon" size={24} />
          <div>
            <strong>Success!</strong>
            <p>Creator added successfully!</p>
          </div>
        </div>
      )}

      {submitError && (
        <div className="alert alert-error">
          <AlertTriangle className="alert-icon" size={24} />
          <div>
            <strong>Error</strong>
            <p>{submitError}</p>
          </div>
        </div>
      )}

      <form className="add-creator-form" onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="name" className="form-label">
            <User className="label-icon" size={16} />
            Creator Name *
          </label>
          <input
            type="text"
            id="name"
            name="name"
            value={formData.name}
            onChange={handleInputChange}
            className="form-input"
            placeholder="Enter creator name"
            required
          />
        </div>

        <div className="form-group">
          <label htmlFor="social_media_select" className="form-label">
            <Instagram className="label-icon" size={16} />
            Social Media Platform
          </label>
          <div className="social-media-selector">
            <select
              id="social_media_select"
              value={selectedSocialMedia}
              onChange={handleSocialMediaChange}
              className="form-select"
            >
              <option value="">Select a platform</option>
              {socialMediaOptions.map(option => {
                const IconComponent = option.icon
                return (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                )
              })}
            </select>
          </div>
        </div>

        {selectedSocialMedia && (
          <div className="form-group">
            <label htmlFor="social_media_handle" className="form-label">
              {(() => {
                const selectedOption = socialMediaOptions.find(opt => opt.value === selectedSocialMedia)
                const IconComponent = selectedOption ? selectedOption.icon : Instagram
                return (
                  <>
                    <IconComponent className="label-icon" size={16} />
                    {selectedOption ? selectedOption.label : 'Social Media'} Handle
                  </>
                )
              })()}
            </label>
            <div className="input-with-prefix">
              <span className="input-prefix">@</span>
              <input
                type="text"
                id="social_media_handle"
                name="social_media_handle"
                value={socialMediaHandle}
                onChange={handleSocialMediaHandleChange}
                className="form-input"
                placeholder={
                  selectedSocialMedia === 'youtube' 
                    ? 'channel or username' 
                    : selectedSocialMedia === 'facebook'
                    ? 'username or page'
                    : selectedSocialMedia === 'linkedin'
                    ? 'profile name'
                    : 'username'
                }
              />
            </div>
          </div>
        )}

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="audio_price" className="form-label">
              <Mic className="label-icon" size={16} />
              Audio Call Price (₹/min)
            </label>
            <input
              type="number"
              id="audio_price"
              name="audio_price"
              value={formData.audio_price}
              onChange={handleInputChange}
              className="form-input"
              placeholder="0.00"
              min="0"
              step="0.01"
            />
          </div>

          <div className="form-group">
            <label htmlFor="video_price" className="form-label">
              <Video className="label-icon" size={16} />
              Video Call Price (₹/min)
            </label>
            <input
              type="number"
              id="video_price"
              name="video_price"
              value={formData.video_price}
              onChange={handleInputChange}
              className="form-input"
              placeholder="0.00"
              min="0"
              step="0.01"
            />
          </div>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="city" className="form-label">
              <Building className="label-icon" size={16} />
              City
            </label>
            <input
              type="text"
              id="city"
              name="city"
              value={formData.city}
              onChange={handleInputChange}
              className="form-input"
              placeholder="Enter city"
            />
          </div>

          <div className="form-group">
            <label htmlFor="state" className="form-label">
              <Map className="label-icon" size={16} />
              State
            </label>
            <input
              type="text"
              id="state"
              name="state"
              value={formData.state}
              onChange={handleInputChange}
              className="form-input"
              placeholder="Enter state"
            />
          </div>
        </div>

        <div className="form-group">
          <label className="form-label">
            <Target className="label-icon" size={16} />
            Categories *
          </label>
          <div className="categories-selector">
            {categories.map(category => (
              <button
                key={category.id}
                type="button"
                className={`category-select-btn ${formData.categories.includes(category.id) ? 'selected' : ''}`}
                onClick={() => handleCategoryToggle(category.id)}
              >
                {category.name}
                {formData.categories.includes(category.id) && <Check className="check-icon" size={14} />}
              </button>
            ))}
          </div>
          {formData.categories.length === 0 && (
            <p className="form-hint">Please select at least one category</p>
          )}
        </div>

        <button 
          type="submit" 
          className="btn-submit"
          disabled={submitting || formData.categories.length === 0}
        >
          {submitting ? (
            <>
              <span className="spinner"></span>
              Adding Creator...
            </>
          ) : (
            <>
              <Plus className="btn-icon" size={18} />
              Add Creator
            </>
          )}
        </button>
      </form>

      {/* Success Modal */}
      {showSuccessModal && (
        <div className="modal-overlay" onClick={() => {
          setShowSuccessModal(false)
          if (onSuccess) onSuccess()
        }}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <CheckCircle className="modal-success-icon" size={48} />
              <h3 className="modal-title">Creator Added Successfully!</h3>
            </div>
            <div className="modal-body">
              <p>The creator has been added to the platform.</p>
            </div>
            <div className="modal-footer">
              <button 
                className="btn-modal-close"
                onClick={() => {
                  setShowSuccessModal(false)
                  if (onSuccess) onSuccess()
                }}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default App

