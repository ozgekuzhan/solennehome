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
    'zebra-blinds': 'Zebra Blinds',
    'roller-blinds': 'Roller Blinds',
    'screen-roller-blinds': 'Solar Screen Blinds',
    'sheer-curtains': 'Curtains',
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

// Old product links (products.html#zebra) now have their own pages
const LEGACY_PRODUCT_PAGES = {
    'blinds': 'blinds.html',
    'zebra': 'zebra-blinds.html',
    'roller': 'roller-blinds.html',
    'screen-roller': 'screen-roller-blinds.html',
    'roman-blinds': 'roman-blinds.html',
    'motorized-blinds': 'motorized-blinds.html',
    'curtains': 'curtains.html',
    'sheer': 'sheer-curtains.html',
    'drapery': 'drapery.html',
    'decorative-drapery': 'decorative-drapery.html',
    'motorized-curtains': 'motorized-curtains.html',
    'motorization': 'motorization.html',
    'motorized-products': 'motorized-products.html',
    'home-accents': 'home-accents.html',
    'natural-stone-art': 'natural-stone-art.html',
    'custom-cushions': 'custom-cushions.html'
};

function initProductCatalog() {
    if (!/\/products\.html$/.test(window.location.pathname)) return;
    const target = LEGACY_PRODUCT_PAGES[window.location.hash.slice(1)];
    if (target) window.location.replace(target);
}

// Photo protection: block right-click "Save image" and dragging on photos
(function () {
    const isPhoto = (el) => el instanceof Element &&
        !!el.closest('img, picture, .gallery-item, .gslide-media, .collection-media, .product-media');
    document.addEventListener('contextmenu', (e) => { if (isPhoto(e.target)) e.preventDefault(); });
    document.addEventListener('dragstart', (e) => { if (isPhoto(e.target)) e.preventDefault(); });
})();

// Gallery videos: play silently while on screen, pause when scrolled away
(function () {
    const vids = document.querySelectorAll('.gallery-video video');
    if (!vids.length) return;
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduce || !('IntersectionObserver' in window)) return;
    const io = new IntersectionObserver((entries) => {
        entries.forEach((e) => {
            if (e.isIntersecting) { e.target.play().catch(() => {}); } else { e.target.pause(); }
        });
    }, { threshold: 0.4 });
    vids.forEach((v) => io.observe(v));
})();
