// Update progress bar in real-time as slider moves
document.addEventListener('DOMContentLoaded', function() {
    const progressSliders = document.querySelectorAll('.progress-slider');
    const progressBars = document.querySelectorAll('.progress');

    progressSliders.forEach((slider, index) => {
        const progressBar = slider.previousElementSibling;
        const progressText = slider.closest('.progress-section').querySelector('.progress-text');
        const form = slider.closest('.progress-form');

        // Update progress bar and text in real-time as slider moves
        slider.addEventListener('input', function() {
            const value = this.value;
            progressBar.style.width = value + '%';
            progressText.textContent = value + '% Complete';
        });

        // Handle form submission when progress reaches 100%
        slider.addEventListener('change', function() {
            const value = this.value;
            if (value === '100') {
                if (confirm('Task completed! Would you like to archive this task?')) {
                    form.submit();
                } else {
                    // Reset to 99% if user doesn't want to archive
                    this.value = '99';
                    progressBar.style.width = '99%';
                    progressText.textContent = '99% Complete';
                }
            }
        });
    });

    // Star rating hover effect
    const starRatings = document.querySelectorAll('.star-rating');
    starRatings.forEach(rating => {
        const stars = rating.querySelectorAll('label');
        stars.forEach(star => {
            star.addEventListener('mouseover', function() {
                const ratingValue = this.getAttribute('for').split('_')[0].replace('star', '');
                stars.forEach((s, index) => {
                    if (index < ratingValue) {
                        s.style.color = '#ffd700';
                    }
                });
            });

            star.addEventListener('mouseout', function() {
                const checkedStar = rating.querySelector('input:checked');
                if (checkedStar) {
                    const checkedValue = checkedStar.getAttribute('id').split('_')[0].replace('star', '');
                    stars.forEach((s, index) => {
                        if (index < checkedValue) {
                            s.style.color = '#ffd700';
                        } else {
                            s.style.color = '#ddd';
                        }
                    });
                } else {
                    stars.forEach(s => s.style.color = '#ddd');
                }
            });
        });
    });

    // Menu toggle functionality
    const menuToggle = document.querySelector('.menu-toggle');
    const closeMenu = document.querySelector('.close-menu');
    const sidebar = document.querySelector('.sidebar');
    const overlay = document.querySelector('.overlay');

    function toggleMenu() {
        sidebar.classList.toggle('active');
        overlay.classList.toggle('active');
        document.body.style.overflow = sidebar.classList.contains('active') ? 'hidden' : '';
    }

    if (menuToggle) {
        menuToggle.addEventListener('click', toggleMenu);
    }

    if (closeMenu) {
        closeMenu.addEventListener('click', toggleMenu);
    }

    if (overlay) {
        overlay.addEventListener('click', toggleMenu);
    }

    // Clickable progress bar functionality
    const progressContainers = document.querySelectorAll('.progress-container');
    progressContainers.forEach(container => {
        const progressBar = container.querySelector('.progress-bar');
        const progressInput = container.querySelector('.progress-input');
        const hiddenInput = container.closest('.progress-section').querySelector('input[name="progress"]');
        const form = container.closest('.progress-section').querySelector('.progress-form');
        
        // Initialize progress bar
        if (progressBar) {
            const initialProgress = progressBar.getAttribute('data-progress');
            progressBar.style.width = initialProgress + '%';
            progressInput.value = initialProgress;
            hiddenInput.value = initialProgress;
        }

        // Handle click and drag on progress bar
        let isDragging = false;

        container.addEventListener('mousedown', function(e) {
            isDragging = true;
            updateProgress(e);
        });

        document.addEventListener('mousemove', function(e) {
            if (isDragging) {
                updateProgress(e);
            }
        });

        document.addEventListener('mouseup', function() {
            isDragging = false;
            // Check if progress is 100% and form has auto-submit class
            if (progressInput.value == 100 && form.classList.contains('auto-submit')) {
                hiddenInput.value = 100;
                form.submit();
            }
        });

        function updateProgress(e) {
            const rect = container.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const percentage = Math.max(0, Math.min(100, (x / rect.width) * 100));
            
            progressBar.style.width = percentage + '%';
            progressInput.value = percentage;
            hiddenInput.value = percentage;
            progressBar.setAttribute('data-progress', percentage);

            // Check if progress is 100% and form has auto-submit class
            if (percentage == 100 && form.classList.contains('auto-submit')) {
                form.submit();
            }
        }
    });

    // Progress bar functionality
    progressSliders.forEach(slider => {
        const progressBar = slider.previousElementSibling;
        const progressText = slider.closest('.progress-section').querySelector('.progress-text');
        const form = slider.closest('.progress-form');

        // Update progress bar and text when slider changes
        slider.addEventListener('input', function() {
            const value = this.value;
            progressBar.style.width = value + '%';
            progressText.textContent = value + '% Complete';

            // Auto-submit form when progress reaches 100%
            if (value === '100') {
                form.submit();
            }
        });

        // Update on mouse move for smoother interaction
        slider.addEventListener('mousemove', function() {
            const value = this.value;
            progressBar.style.width = value + '%';
            progressText.textContent = value + '% Complete';
        });
    });
}); 