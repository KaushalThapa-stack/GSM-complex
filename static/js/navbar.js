function openSearch() {
    document.querySelector(".navbar").classList.add("search-active");
}

function closeSearch() {
    document.querySelector(".navbar").classList.remove("search-active");
}

// responsive nav menu

function openMenu() {
    document.querySelector(".navbar").classList.add("menu-open");
}

function closeMenu() {
    document.querySelector(".navbar").classList.remove("menu-open");
}

// Close menu ONLY when clicking real links (not dropdown parents)
document.addEventListener('DOMContentLoaded', function(){
    // Close menu ONLY when clicking real links (not dropdown parents)
    document.querySelectorAll(".nav-links > li:not(.dropdown):not(.mobile-close)").forEach(item => {
        item.addEventListener("click", () => {
            document.querySelector(".navbar").classList.remove("menu-open");
        });
    });

    // Close menu when clicking dropdown menu item
    document.querySelectorAll(".dropdown-menu li").forEach(item => {
        item.addEventListener("click", (e) => {
            // If it's a link inside li, don't prevent default, just close menu
            if (e.target.tagName !== 'A') {
                document.querySelector(".navbar").classList.remove("menu-open");
            }
        });
    });

    // Handle dropdown toggle on click (desktop & mobile)
    // Use event delegation for dropdown toggles (more robust)
    document.addEventListener('click', function(e){
        const link = e.target.closest('.dropdown > a');
        if (link){
            console.log('navbar: dropdown anchor clicked', link.textContent.trim());
            e.preventDefault();
            e.stopPropagation();
            const dropdownParent = link.closest('.dropdown');
            document.querySelectorAll('.dropdown.open').forEach(d => { if (d !== dropdownParent) d.classList.remove('open'); });
            dropdownParent.classList.toggle('open');
            console.log('navbar: toggled open state ->', dropdownParent.classList.contains('open'));
            return false;
        }
    });

    // Close open dropdowns when clicking outside
    document.addEventListener('click', function(e){
        const isInside = e.target.closest('.dropdown');
        if (!isInside){
            document.querySelectorAll('.dropdown.open').forEach(d=>d.classList.remove('open'));
        }
    });

    // Placeholder typing effect
    const input = document.getElementById("searchInput");
    if (input) {
        const placeholders = [
          'Search "T-shirts"',
          'Search "shoes"',
          'Search "Combos"',
          'Search "Pants"'
        ];

        let i = 0, j = 0, currentText = "", isDeleting = false;

        function typeEffect() {
          const fullText = placeholders[i];
          currentText = isDeleting
            ? fullText.substring(0, j--)
            : fullText.substring(0, j++);

          input.setAttribute("placeholder", currentText);

          let speed = isDeleting ? 50 : 100;
          if (!isDeleting && j === fullText.length) {
            speed = 1500; isDeleting = true;
          } else if (isDeleting && j === 0) {
            isDeleting = false; i = (i + 1) % placeholders.length;
          }

          setTimeout(typeEffect, speed);
        }
        typeEffect();
    }

    const navToggle = document.getElementById('navToggle');
    const mobilePanel = document.getElementById('mobilePanel');
    const mobileClose = document.getElementById('mobileClose');
    navToggle && navToggle.addEventListener('click', function(){ mobilePanel.classList.add('open'); });
    mobileClose && mobileClose.addEventListener('click', function(){ mobilePanel.classList.remove('open'); });
});

