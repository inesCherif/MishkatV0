document.addEventListener('DOMContentLoaded', () => {
    // Theme Toggle Logic
    const themeToggle = document.getElementById('theme-toggle');
    const sunIcon = document.getElementById('sun-icon');
    const moonIcon = document.getElementById('moon-icon');
    
    // Check local storage or system preference
    if (localStorage.getItem('color-theme') === 'dark' || (!('color-theme' in localStorage) && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
        document.documentElement.classList.add('dark');
        sunIcon.classList.remove('hidden');
        moonIcon.classList.add('hidden');
    } else {
        document.documentElement.classList.remove('dark');
        sunIcon.classList.add('hidden');
        moonIcon.classList.remove('hidden');
    }

    themeToggle.addEventListener('click', () => {
        if (document.documentElement.classList.contains('dark')) {
            document.documentElement.classList.remove('dark');
            localStorage.setItem('color-theme', 'light');
            sunIcon.classList.add('hidden');
            moonIcon.classList.remove('hidden');
        } else {
            document.documentElement.classList.add('dark');
            localStorage.setItem('color-theme', 'dark');
            sunIcon.classList.remove('hidden');
            moonIcon.classList.add('hidden');
        }
    });

    // Advanced Filters Toggle
    const advancedToggle = document.getElementById('advanced-toggle');
    const advancedFilters = document.getElementById('advanced-filters');
    
    advancedToggle.addEventListener('click', () => {
        advancedFilters.classList.toggle('hidden');
    });

    // Search Logic
    const searchForm = document.getElementById('search-form');
    const searchInput = document.getElementById('search-input');
    const collectionFilter = document.getElementById('collection-filter');
    const modeFilter = document.getElementById('mode-filter');
    const resultsContainer = document.getElementById('results-container');
    const initialState = document.getElementById('initial-state');
    const loadingState = document.getElementById('loading-state');
    const noResults = document.getElementById('no-results');
    const template = document.getElementById('result-card-template');

    searchForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const query = searchInput.value.trim();
        if (!query) return;

        // UI State: Loading
        initialState.classList.add('hidden');
        noResults.classList.add('hidden');
        loadingState.classList.remove('hidden');
        
        // Clear previous results (keep states)
        Array.from(resultsContainer.children).forEach(child => {
            if (!['initial-state', 'loading-state', 'no-results'].includes(child.id)) {
                child.remove();
            }
        });

        try {
            const params = new URLSearchParams({
                q: query,
                limit: 20,
                mode: modeFilter.value
            });
            
            // Note: Collection filtering would ideally be server-side, 
            // but for now we can filter client-side or just pass it if API supported it.
            // The current API doesn't support collection filter, so we'll filter client-side if needed
            // or just ignore for this stage as per API spec.
            
            const response = await fetch(`/search?${params}`);
            if (!response.ok) throw new Error('Search failed');
            
            const data = await response.json();
            
            loadingState.classList.add('hidden');
            
            if (data.results.length === 0) {
                noResults.classList.remove('hidden');
                return;
            }

            // Render Results
            const collection = collectionFilter.value;
            
            data.results.forEach(hadith => {
                // Client-side filtering if collection is selected
                if (collection && hadith.collection !== collection) return;

                const clone = template.content.cloneNode(true);
                
                // Populate Data
                clone.querySelector('.collection-badge').textContent = formatCollectionName(hadith.collection);
                clone.querySelector('.hadith-number').textContent = hadith.number;
                clone.querySelector('.arabic-text').textContent = hadith.arabic;
                
                // Handle Highlighting in English Text
                // The API returns highlighted text with ANSI codes (\033[93m...\033[0m)
                // We need to convert these to HTML spans
                const highlightedEnglish = hadith.english
                    .replace(/\u001b\[93m/g, '<span class="highlight-match">')
                    .replace(/\u001b\[0m/g, '</span>');
                
                clone.querySelector('.english-text').innerHTML = highlightedEnglish;
                
                resultsContainer.appendChild(clone);
            });
            
            // Check if client-side filtering resulted in empty list
            if (resultsContainer.children.length <= 3) { // 3 state divs
                 noResults.classList.remove('hidden');
            }

        } catch (error) {
            console.error('Error:', error);
            loadingState.classList.add('hidden');
            alert('An error occurred while searching. Please try again.');
        }
    });

    function formatCollectionName(name) {
        const map = {
            'bukhari': 'Sahih al-Bukhari',
            'muslim': 'Sahih Muslim',
            'abudawud': 'Sunan Abi Dawud',
            'tirmidhi': 'Jami` at-Tirmidhi',
            'nasai': 'Sunan an-Nasa\'i',
            'ibnmajah': 'Sunan Ibn Majah',
            'malik': 'Muwatta Malik',
            'riyadussalihin': 'Riyad as-Salihin'
        };
        return map[name] || name;
    }
});
