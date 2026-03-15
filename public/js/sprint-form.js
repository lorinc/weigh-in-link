document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('sprintForm');
    const topTitleInput = document.getElementById('titleInput');
    const formTitleInput = document.getElementById('title');
    const welcomeInput = document.getElementById('welcome_message');
    const startsAtInput = document.getElementById('starts_at');
    const endsAtInput = document.getElementById('ends_at');
    const submitBtn = document.getElementById('submitBtn');
    const errorMessage = document.getElementById('errorMessage');
    const datePreview = document.getElementById('datePreview');

    const titleCounter = document.getElementById('titleCounter');
    const welcomeCounter = document.getElementById('welcomeCounter');

    // Auto-focus the title input on page load
    topTitleInput.focus();

    // Sync top title input with form title input and update styling
    topTitleInput.addEventListener('input', function() {
        // Sync with hidden form field
        if (formTitleInput) {
            formTitleInput.value = this.value;
        }
        
        // Update character counter
        if (titleCounter) {
            titleCounter.textContent = `${this.value.length}/100`;
        }
        
        // Update styling based on content
        if (this.value.trim()) {
            this.classList.remove('text-gray-400', 'italic');
            this.classList.add('text-gray-900');
        } else {
            this.classList.remove('text-gray-900');
            this.classList.add('text-gray-400', 'italic');
        }
    });

    // Auto-expand welcome message textarea
    function autoExpandTextarea(textarea) {
        textarea.style.height = 'auto';
        textarea.style.height = textarea.scrollHeight + 'px';
    }

    welcomeInput.addEventListener('input', function() {
        if (welcomeCounter) {
            welcomeCounter.textContent = `${this.value.length}/500`;
        }
        autoExpandTextarea(this);
    });

    // Initial expansion on page load
    autoExpandTextarea(welcomeInput);

    function calculateDates() {
        const now = new Date();
        const selectedDuration = parseInt(document.querySelector('input[name="duration"]:checked').value);
        
        const startDate = now;
        const endDate = new Date(now.getTime() + (selectedDuration * 24 * 60 * 60 * 1000));
        
        startsAtInput.value = startDate.toISOString();
        endsAtInput.value = endDate.toISOString();
        
        const formatOptions = { 
            month: 'short', 
            day: 'numeric'
        };
        
        const startStr = startDate.toLocaleString('en-US', formatOptions);
        const endStr = endDate.toLocaleString('en-US', formatOptions);
        
        datePreview.textContent = `(${startStr} → ${endStr})`;
    }

    const durationRadios = document.querySelectorAll('input[name="duration"]');
    durationRadios.forEach(radio => {
        radio.addEventListener('change', calculateDates);
    });

    calculateDates();

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        errorMessage.classList.add('hidden');
        submitBtn.disabled = true;
        submitBtn.textContent = 'Creating Sprint...';

        // Get selected vote count from radio buttons
        const selectedVote = document.querySelector('input[name="support_budget"]:checked');
        const voteCount = selectedVote ? parseInt(selectedVote.value) : 5;

        const formData = {
            title: titleInput.value.trim(),
            welcome_message: welcomeInput.value.trim(),
            starts_at: new Date(startsAtInput.value).toISOString(),
            ends_at: new Date(endsAtInput.value).toISOString(),
            support_budget: voteCount,
            email_verification_required: document.getElementById('email_verification_required').checked
        };

        try {
            const response = await fetch('/api/v1/sprints', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Failed to create sprint');
            }

            window.location.href = `/sprint/${data.sprint_id}/confirmation?admin_token=${data.admin_token}`;

        } catch (error) {
            errorMessage.textContent = error.message;
            errorMessage.classList.remove('hidden');
            submitBtn.disabled = false;
            submitBtn.textContent = 'Create Sprint';
        }
    });
});
