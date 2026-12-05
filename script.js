document.addEventListener('DOMContentLoaded', function() {
    initSmoothScrolling();
    initFAQAccordion();
    initFormHandling();
    initGLightbox();
    initReviewsCarousel();
    initScrollToTop();
    initMobileMenu();
    initProductCatalog();
    initQuotePrefill();
});

// Pre-select the product when arriving from a product card or product page
const QUOTE_PRODUCT_MAP = {
    'zebra': 'Zebra Blinds',
    'roller': 'Roller Blinds',
    'screen-roller': 'Solar Screen Blinds',
    'roman-blinds': 'Roman Shades',
    'motorized-blinds': 'Motorized Window Coverings',
    'motorized-curtains': 'Motorized Window Coverings',
    'motorized-products': 'Motorized Window Coverings',
    'motorization': 'Motorized Window Coverings',
    'curtains': 'Curtains',
    'sheer': 'Curtains',
    'drapery': 'Curtains',
    'decorative-drapery': 'Curtains',
    'home-accents': 'Other',
    'natural-stone-art': 'Other',
    'custom-cushions': 'Other'
};

function initQuotePrefill() {
    const select = document.getElementById('product');
    if (!select) return;
    const param = (new URLSearchParams(window.location.search).get('product') || '').toLowerCase().replace(/[\s+]+/g, '-');
    const value = QUOTE_PRODUCT_MAP[param];
    if (value) select.value = value;
}

function initSmoothScrolling() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const href = this.getAttribute('href');
            const target = document.querySelector(href);
            if (target) {
                const headerHeight = document.querySelector('header').offsetHeight;
                const targetPosition = target.offsetTop - headerHeight;

                window.scrollTo({
                    top: targetPosition,
                    behavior: 'smooth'
                });

                if (href === '#quoteName' && target.tagName === 'INPUT') {
                    setTimeout(() => {
                        target.focus();
                    }, 1000);
                }
            }
        });
    });
}

function initFAQAccordion() {
    const faqItems = document.querySelectorAll('.faq-item');

    faqItems.forEach(item => {
        item.addEventListener('click', function() {
            const isActive = this.classList.contains('active');

            faqItems.forEach(otherItem => {
                otherItem.classList.remove('active');
            });

            if (!isActive) {
                this.classList.add('active');
            }
        });
    });
}

function initFormHandling() {
    document.querySelectorAll('#quoteForm, #quoteFormIndex').forEach(form => {
        form.addEventListener('submit', async function(e) {
            e.preventDefault();

            const submitButton = this.querySelector('button[type="submit"]');
            const originalText = submitButton.textContent;

            submitButton.textContent = 'Sending...';
            submitButton.disabled = true;

            try {
                const response = await fetch(this.action, {
                    method: 'POST',
                    body: new FormData(this),
                    headers: {
                        'Accept': 'application/json'
                    }
                });

                if (response.ok) {
                    showNotification('Thank you! We will contact you within 24 hours.', 'success');
                    this.reset();
                } else {
                    showNotification('Something went wrong. Please try again.', 'error');
                }
            } catch (error) {
                showNotification('Connection error. Please try again.', 'error');
            } finally {
                submitButton.textContent = originalText;
                submitButton.disabled = false;
            }
        });
    });
}

function initGLightbox() {
    if (typeof GLightbox === 'undefined' || !document.querySelector('.glightbox')) {
        return;
    }

    GLightbox({
        touchNavigation: true,
        loop: true,
        autoplayVideos: false
    });
}

function initReviewsCarousel() {
    const track = document.querySelector('.reviews-track');
    const slides = document.querySelectorAll('.review-slide');
    const dots = document.querySelectorAll('.dot');
    const prevBtn = document.getElementById('prevReview');
    const nextBtn = document.getElementById('nextReview');

    if (!track || !prevBtn || !nextBtn || slides.length === 0) {
        return;
    }

    let currentSlide = 0;

    function showSlide(index) {
        const translateX = -index * 100;
        track.style.transform = `translateX(${translateX}%)`;
        
        dots.forEach((dot, i) => {
            dot.classList.toggle('active', i === index);
        });
        
        currentSlide = index;
    }

    function nextSlide() {
        currentSlide = (currentSlide + 1) % slides.length;
        showSlide(currentSlide);
    }

    function prevSlide() {
        currentSlide = currentSlide === 0 ? slides.length - 1 : currentSlide - 1;
        showSlide(currentSlide);
    }

    nextBtn.addEventListener('click', nextSlide);
    prevBtn.addEventListener('click', prevSlide);

    dots.forEach((dot, index) => {
        dot.addEventListener('click', () => showSlide(index));
    });

    setInterval(nextSlide, 5000);
}

function showNotification(message, type = 'success') {
    const existingNotification = document.querySelector('.notification');
    if (existingNotification) {
        existingNotification.remove();
    }

    const notification = document.createElement('div');
    notification.className = 'notification';
    notification.textContent = message;

    Object.assign(notification.style, {
        position: 'fixed',
        top: '20px',
        right: '20px',
        padding: '15px 20px',
        backgroundColor: type === 'success' ? '#38a169' : '#e53e3e',
        color: 'white',
        borderRadius: '8px',
        boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
        zIndex: '10000',
        transform: 'translateX(400px)',
        transition: 'transform 0.3s ease'
    });

    document.body.appendChild(notification);

    requestAnimationFrame(() => {
        notification.style.transform = 'translateX(0)';
    });

    setTimeout(() => {
        notification.style.transform = 'translateX(400px)';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}


function initScrollToTop() {
    const scrollToTopBtn = document.getElementById('scrollToTop');

    if (!scrollToTopBtn) return;

    window.addEventListener('scroll', function() {
        if (window.scrollY > 100) {
            scrollToTopBtn.classList.add('show');
        } else {
            scrollToTopBtn.classList.remove('show');
        }
    });

    scrollToTopBtn.addEventListener('click', function(e) {
        e.preventDefault();
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
}

function initMobileMenu() {
    const mobileMenuToggle = document.querySelector('.mobile-menu-toggle');
    const navLinks = document.querySelector('.nav-links');

    if (!mobileMenuToggle || !navLinks) return;

    mobileMenuToggle.addEventListener('click', function() {
        navLinks.classList.toggle('show');

        // Update toggle icon
        const icon = this.querySelector('span');
        if (navLinks.classList.contains('show')) {
            icon.innerHTML = '✕';
        } else {
            icon.innerHTML = '☰';
        }
    });

    const mobileQuery = window.matchMedia('(max-width: 1150px)');

    // Close menu when clicking on a link; on mobile, category links expand their submenu instead
    navLinks.querySelectorAll('a').forEach(link => {
        link.addEventListener('click', function(e) {
            const item = this.parentElement;
            if (mobileQuery.matches && item.classList.contains('has-dropdown')) {
                e.preventDefault();
                item.classList.toggle('open');
                return;
            }

            navLinks.classList.remove('show');
            const icon = mobileMenuToggle.querySelector('span');
            icon.innerHTML = '☰';
        });
    });

    // Close menu when clicking outside
    document.addEventListener('click', function(e) {
        if (!mobileMenuToggle.contains(e.target) && !navLinks.contains(e.target)) {
            navLinks.classList.remove('show');
            const icon = mobileMenuToggle.querySelector('span');
            icon.innerHTML = '☰';
        }
    });
}

const PRODUCT_CATALOG = [
    {
        slug: 'blinds',
        name: 'Blinds',
        icon: 'fa-window-maximize',
        intro: 'Made-to-measure blinds that balance light, privacy and quiet elegance.',
        products: [
            {
                slug: 'zebra',
                name: 'Zebra',
                badge: 'Most Loved',
                image: 'img/products/ZEBRA2.jpeg',
                options: ['Light Filtering', 'Blackout'],
                description: 'Alternating sheer and opaque bands glide past each other, so you can move from soft, filtered daylight to full privacy with a single pull.'
            },
            {
                slug: 'roller',
                name: 'Roller',
                badge: 'An Everyday Essential',
                image: 'img/products/Roller Shades 133.jpg',
                options: ['Light Filtering', 'Blackout'],
                description: 'Sleek and versatile, roller blinds offer smooth light control and a clean, minimal look in light-filtering or blackout fabrics.'
            },
            {
                slug: 'screen-roller',
                name: 'Screen Roller',
                badge: 'View Preserving',
                image: 'img/products/grey-screen-blind.jpg',
                optionsLabel: 'Openness Factor',
                options: ['1%', '3%', '5%'],
                guide: 'screenOpenness',
                description: 'Woven screen fabrics cut glare and UV while keeping your view of the outdoors, ideal for sun-filled living rooms and offices.'
            },
            {
                slug: 'roman-blinds',
                name: 'Roman Blinds',
                badge: 'Tailored Classic',
                image: null,
                options: ['Light Filtering', 'Blackout'],
                description: 'Soft fabric folds that stack neatly as they rise, bringing the warmth of drapery with the tidy profile of a blind.'
            },
            {
                slug: 'motorized-blinds',
                name: 'Motorized Blinds',
                badge: 'Effortless Control',
                image: null,
                description: 'Any of our blinds, raised and lowered at the touch of a remote, a wall switch, your phone or a schedule you set once.'
            }
        ]
    },
    {
        slug: 'curtains',
        name: 'Curtains',
        icon: 'fa-person-booth',
        intro: 'Premium fabrics, tailored to your windows and finished by hand.',
        products: [
            {
                slug: 'sheer',
                name: 'Sheer',
                badge: 'Daylight Harmony',
                image: 'img/products/Tulle - Sheer Curtains 4.jpg',
                description: 'Light, airy sheers that soften daylight and add privacy without darkening the room.'
            },
            {
                slug: 'drapery',
                name: 'Drapery',
                badge: 'Timeless Elevation',
                image: 'img/products/Drapery 2.jpg',
                description: 'Custom drapes in premium fabrics that elevate any room with rich textures, colors and effortless style.'
            },
            {
                slug: 'decorative-drapery',
                name: 'Decorative Drapery',
                badge: 'Statement Pieces',
                image: null,
                description: 'Layered panels, bold patterns and refined headings designed to frame a window and finish the room.'
            },
            {
                slug: 'motorized-curtains',
                name: 'Motorized Curtains',
                badge: 'Silent Tracks',
                image: null,
                description: 'Whisper-quiet motorized tracks that open and close your curtains on command or on schedule.'
            }
        ]
    },
    {
        slug: 'motorization',
        name: 'Motorization',
        icon: 'fa-sliders-h',
        intro: 'Smart, quiet motors that bring your window fashions to life.',
        products: [
            {
                slug: 'motorized-products',
                name: 'Motorized Products',
                badge: 'Smart Home Ready',
                image: null,
                description: 'Battery or hard-wired motors, remotes, wall switches and smart-home integration for blinds and curtains throughout your home.'
            }
        ]
    },
    {
        slug: 'home-accents',
        name: 'Home Accents',
        icon: 'fa-gem',
        intro: 'Finishing touches that make a space feel complete.',
        products: [
            {
                slug: 'natural-stone-art',
                name: 'Natural Stone Art',
                badge: 'One of a Kind',
                image: null,
                description: 'Handcrafted art pieces in natural stone, each with its own veining, texture and character.'
            },
            {
                slug: 'custom-cushions',
                name: 'Custom Cushions',
                badge: 'Made to Match',
                image: null,
                description: 'Cushions sewn from the same premium fabrics as your curtains, for a cohesive, designer-finished room.'
            }
        ]
    }
];

const PRODUCT_HIGHLIGHTS = [
    ['fa-ruler-combined', 'Custom made to your exact measurements'],
    ['fa-home', '100% free in-home estimation'],
    ['fa-tools', 'Professional installation included']
];

const PRODUCT_GUIDES = {
    screenOpenness: `
        <section class="product-guide">
            <h3>Which One Should You Choose?</h3>
            <ul>
                <li><strong>1% Openness:</strong> Maximum sun control, reduced glare, and greater daytime privacy. Ideal for bedrooms and windows with strong direct sunlight.</li>
                <li><strong>3% Openness:</strong> A balanced combination of natural light, outside visibility, and sun protection. Ideal for living rooms and everyday use.</li>
                <li><strong>5% Openness:</strong> Allows more natural light and provides better visibility to the outside. Ideal for kitchens and windows overlooking gardens or backyards.</li>
            </ul>
            <h3>Important Notes</h3>
            <ul>
                <li>A 1% openness factor does not mean that only 1% of sunlight passes through the fabric. It refers to the physical open area of the weave.</li>
                <li>Actual light transmission and UV protection also depend on fabric colour and construction.</li>
                <li>Solar screen fabrics provide daytime privacy, but they do not provide nighttime privacy when indoor lights are on.</li>
            </ul>
        </section>
    `
};

function productOptions(item) {
    if (!item.options) return '';
    const label = item.optionsLabel ? `<span class="product-options-label">${item.optionsLabel}:</span> ` : '';
    return `<p class="product-options">${label}${item.options.join('<span class="sep">|</span>')}</p>`;
}

function productMedia(item, icon) {
    if (item.image) {
        return `<img src="${item.image}" alt="${item.name}" width="400" height="300">`;
    }
    return `<div class="media-placeholder"><i class="fas ${icon}"></i><span>${item.name}</span></div>`;
}

function initProductCatalog() {
    const sidebar = document.getElementById('catalogSidebar');
    const content = document.getElementById('catalogContent');

    if (!sidebar || !content) return;

    sidebar.innerHTML = PRODUCT_CATALOG.map(category => `
        <div class="sidebar-group">
            <a href="products.html#${category.slug}" data-slug="${category.slug}">${category.name}</a>
            <ul>
                ${category.products.map(product => `
                    <li><a href="products.html#${product.slug}" data-slug="${product.slug}">${product.name}</a></li>
                `).join('')}
            </ul>
        </div>
    `).join('');

    function render() {
        const slug = window.location.hash.slice(1) || PRODUCT_CATALOG[0].slug;
        let category = PRODUCT_CATALOG.find(c => c.slug === slug);
        let product = null;

        if (!category) {
            category = PRODUCT_CATALOG.find(c => c.products.some(p => p.slug === slug)) || PRODUCT_CATALOG[0];
            product = category.products.find(p => p.slug === slug) || null;
        }

        if (product) {
            content.innerHTML = `
                <article class="product-detail">
                    <div class="product-detail-media">${productMedia(product, category.icon)}</div>
                    <div class="product-detail-info">
                        <span class="eyebrow">${category.name}</span>
                        <h2>${product.name}</h2>
                        ${productOptions(product)}
                        <p class="product-badge">${product.badge}</p>
                        <p>${product.description}</p>
                        <ul class="product-highlights">
                            ${PRODUCT_HIGHLIGHTS.map(([icon, text]) => `<li><i class="fas ${icon}"></i>${text}</li>`).join('')}
                        </ul>
                        <a href="contact.html?product=${product.slug}#quoteForm" class="btn-primary"><i class="fas fa-home me-2"></i>Get a Quote</a>
                    </div>
                </article>
                ${product.guide ? PRODUCT_GUIDES[product.guide] : ''}
            `;
        } else {
            content.innerHTML = `
                <div class="products-grid">
                    ${category.products.map(item => `
                        <div class="product-card">
                            <div class="product-image">
                                <a href="products.html#${item.slug}">${productMedia(item, category.icon)}</a>
                            </div>
                            <div class="product-content">
                                <h3>${item.name}</h3>
                                ${productOptions(item)}
                                <p class="product-badge">${item.badge}</p>
                                <p>${item.description}</p>
                                <a href="products.html#${item.slug}" class="product-link"><i class="fas fa-arrow-right me-1"></i>View Details</a>
                            </div>
                        </div>
                    `).join('')}
                </div>
            `;
        }

        const current = product || category;
        document.getElementById('catalogTitle').textContent = current.name;
        document.getElementById('catalogLead').textContent = category.intro;
        document.title = `${current.name} | Solenne Home`;

        sidebar.querySelectorAll('a').forEach(link => {
            link.classList.toggle('active', link.dataset.slug === current.slug);
        });

        document.querySelectorAll('.nav-links > .has-dropdown > a').forEach(link => {
            link.classList.toggle('active', link.getAttribute('href') === `products.html#${category.slug}`);
        });
    }

    window.addEventListener('hashchange', () => {
        render();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
    render();
}
