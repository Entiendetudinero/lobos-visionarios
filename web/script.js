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
    const animateElements = document.querySelectorAll('.feature-card, .module-card, .section-title, .hero-content, .hero-image');
    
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

// ===== COUNTDOWN TIMER (Circular Scarcity Logic) =====
(function() {
    const TIMER_ID = 'countdown-timer';
    const STORAGE_KEY = 'lv_offer_deadline';
    const CYCLE_DURATION = 24 * 60 * 60 * 1000; // 24 Horas exactas

    function initTimer() {
        let deadline = localStorage.getItem(STORAGE_KEY);
        const now = Date.now();

        // Si no hay fecha o la fecha ya pasó (el ciclo terminó), creamos uno nuevo
        if (!deadline || now > parseInt(deadline)) {
            deadline = now + CYCLE_DURATION;
            localStorage.setItem(STORAGE_KEY, deadline);
        }
        
        return parseInt(deadline);
    }

    let deadline = initTimer();

    function updateClock() {
        const now = Date.now();
        let remaining = deadline - now;

        // Si expira mientras el usuario ve la página, reiniciamos suavemente
        if (remaining <= 0) {
            deadline = now + CYCLE_DURATION;
            localStorage.setItem(STORAGE_KEY, deadline);
            remaining = CYCLE_DURATION;
        }

        const display = document.getElementById(TIMER_ID);
        if (!display) return;

        const h = Math.floor(remaining / 3600000);
        const m = Math.floor((remaining % 3600000) / 60000);
        const s = Math.floor((remaining % 60000) / 1000);

        display.textContent = `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;

        // EFECTO DE URGENCIA: Si queda menos de 2 horas, activar pulso
        if (h < 2) {
            display.style.color = '#ff4444';
            display.style.animation = 'pulse-urgency 1s infinite alternate';
        } else {
            display.style.color = ''; // Color original
            display.style.animation = '';
        }
    }

    // Inyectar la animación de pulso dinámicamente si no existe
    if (!document.getElementById('timer-style')) {
        const style = document.createElement('style');
        style.id = 'timer-style';
        style.innerHTML = `
            @keyframes pulse-urgency {
                from { opacity: 1; transform: scale(1); text-shadow: 0 0 0px red; }
                to { opacity: 0.8; transform: scale(1.05); text-shadow: 0 0 10px red; }
            }
        `;
        document.head.appendChild(style);
    }

    updateClock();
    setInterval(updateClock, 1000);
})();

// ===== SPOTS COUNTER (Scarcity — Circular) =====
(function() {
    const SPOTS_KEY = 'lv_spots_left';
    let spots = parseInt(localStorage.getItem(SPOTS_KEY)) || Math.floor(Math.random() * 4) + 7;
    
    function updateDisplay() {
        document.querySelectorAll('#spots-count, #hero-spots').forEach(el => { 
            if(el) {
                el.textContent = spots;
                if (spots <= 3) el.style.color = '#ff4444';
            }
        });
    }

    setInterval(() => {
        if (spots > 2 && Math.random() < 0.2) {
            spots--;
            localStorage.setItem(SPOTS_KEY, spots);
            updateDisplay();
        }
        // Si llega a 2, se queda ahí un tiempo para simular "últimos cupos"
    }, 45000);

    updateDisplay();
})();

// ===== SOCIAL PROOF TOAST NOTIFICATIONS =====
(function() {
    const buyers = [
        { name: 'Carlos M.', country: 'México', flag: '🇲🇽', time: 'hace 2 min' },
        { name: 'Laura G.', country: 'Colombia', flag: '🇨🇴', time: 'hace 5 min' },
        { name: 'Diego R.', country: 'Argentina', flag: '🇦🇷', time: 'hace 8 min' },
        { name: 'Sofía V.', country: 'España', flag: '🇪🇸', time: 'hace 11 min' },
        { name: 'Miguel A.', country: 'Chile', flag: '🇨🇱', time: 'hace 14 min' },
        { name: 'Valentina P.', country: 'Perú', flag: '🇵🇪', time: 'hace 18 min' },
        { name: 'Andrés F.', country: 'Venezuela', flag: '🇻🇪', time: 'hace 22 min' },
        { name: 'Daniela C.', country: 'Uruguay', flag: '🇺🇾', time: 'hace 25 min' },
        { name: 'Javier L.', country: 'México', flag: '🇲🇽', time: 'hace 3 min' },
        { name: 'María T.', country: 'Ecuador', flag: '🇪🇨', time: 'hace 7 min' },
    ];
    const container = document.getElementById('toast-container');
    let idx = 0;
    function showToast() {
        const buyer = buyers[idx % buyers.length];
        idx++;
        const initials = buyer.name.split(' ').map(n => n[0]).join('');
        const toast = document.createElement('div');
        toast.className = 'toast';
        toast.innerHTML = `
            <div class="toast-avatar">${initials}</div>
            <div class="toast-body">
                <div class="toast-name">${buyer.name} — ${buyer.country}</div>
                <div class="toast-action">✅ Acaba de adquirir la Guía PRO</div>
                <div class="toast-time">${buyer.time}</div>
            </div>
            <div class="toast-flag">${buyer.flag}</div>
        `;
        container.appendChild(toast);
        setTimeout(() => {
            toast.style.transition = 'all 0.5s ease';
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(-120%)';
            setTimeout(() => toast.remove(), 500);
        }, 5000);
    }
    // First toast after 4 seconds, then every 15-25 seconds
    setTimeout(() => {
        showToast();
        setInterval(showToast, Math.random() * 10000 + 15000);
    }, 4000);
})();

// ===== WHATSAPP FORM =====
const waForm = document.getElementById('wa-form');
if (waForm) {
    waForm.addEventListener('submit', function(e) {
        e.preventDefault();
        const name = document.getElementById('wa-name').value.trim();

        // Mensaje exacto del brief de marca
        const msg = encodeURIComponent(`Hola, quiero saber más sobre Dominando la IA PRO`);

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

