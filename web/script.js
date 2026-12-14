// ===== FAQ ACCORDION =====
function toggleFaq(btn) {
    const answer = btn.nextElementSibling;
    const isOpen = btn.classList.contains('open');
    // Close all
    document.querySelectorAll('.faq-q.open').forEach(b => {
        b.classList.remove('open');
        b.nextElementSibling.classList.remove('open');
    });
    // Open clicked if it was closed
    if (!isOpen) {
        btn.classList.add('open');
        answer.classList.add('open');
    }
}

// ===== HAMBURGER MENU =====
const hamburger = document.getElementById('hamburger');
const mainNav   = document.getElementById('main-nav');

if (hamburger && mainNav) {
    hamburger.addEventListener('click', () => {
        hamburger.classList.toggle('open');
        mainNav.classList.toggle('open');
        document.body.style.overflow = mainNav.classList.contains('open') ? 'hidden' : '';
    });

    // Cerrar al hacer clic en un link del menú
    mainNav.querySelectorAll('a').forEach(link => {
        link.addEventListener('click', () => {
            hamburger.classList.remove('open');
            mainNav.classList.remove('open');
            document.body.style.overflow = '';
        });
    });
}

// Scroll Reveal Animation

document.addEventListener('DOMContentLoaded', () => {
    const observerOptions = {
        threshold: 0.1
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, observerOptions);

    // Elements to animate
    const animateElements = document.querySelectorAll('.feature-card, .module-card, .section-title');
    
    animateElements.forEach(el => {
        el.classList.add('reveal');
        observer.observe(el);
    });
});

// Smooth Scroll
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth'
            });
        }
    });
});

// Navbar background change on scroll
window.addEventListener('scroll', () => {
    const navbar = document.querySelector('.navbar');
    if (window.scrollY > 50) {
        navbar.style.background = 'rgba(5, 7, 10, 0.95)';
        navbar.style.padding = '1rem 0';
    } else {
        navbar.style.background = 'rgba(5, 7, 10, 0.8)';
        navbar.style.padding = '1.5rem 0';
    }
});

// Exit Intent Pop-up Logic
let modalShown = false;

document.addEventListener('mouseleave', (e) => {
    if (e.clientY < 0 && !modalShown) {
        document.getElementById('exit-modal').style.display = 'block';
        modalShown = true;
    }
});

// Close Modal
document.querySelector('.close-modal').addEventListener('click', () => {
    document.getElementById('exit-modal').style.display = 'none';
});

window.addEventListener('click', (e) => {
    const modal = document.getElementById('exit-modal');
    if (e.target == modal) {
        modal.style.display = 'none';
    }
});

// ===== WHATSAPP FORM =====
const waForm = document.getElementById('wa-form');
if (waForm) {
    waForm.addEventListener('submit', function(e) {
        e.preventDefault();
        const name = document.getElementById('wa-name').value.trim();

        // Mensaje exacto del brief de marca
        const msg = encodeURIComponent(`Hola, soy ${name}. Quiero saber más sobre Dominando la IA PRO`);

        // Facebook Pixel: Lead desde WhatsApp
        if (typeof fbq !== 'undefined') {
            fbq('track', 'Lead', { content_name: 'WhatsApp Support Lead' });
        }

        window.open(`https://wa.me/34614882187?text=${msg}`, '_blank');
    });
}

// ===== PIXEL TRACKING FUNCTIONS =====

// Clic en botón de compra → evento InitiateCheckout
function trackPurchaseClick() {
    if (typeof fbq !== 'undefined') {
        fbq('track', 'InitiateCheckout', {
            content_name: 'Dominando la IA PRO',
            value: 24.99,
            currency: 'USD'
        });
    }
}

// Usuario llega a la sección CTA → evento ViewContent
const ctaSection = document.getElementById('cta');
if (ctaSection) {
    const ctaObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                if (typeof fbq !== 'undefined') {
                    fbq('track', 'ViewContent', {
                        content_name: 'CTA Section - Dominando la IA PRO',
                        value: 24.99,
                        currency: 'USD'
                    });
                }
                ctaObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });
    ctaObserver.observe(ctaSection);
}

