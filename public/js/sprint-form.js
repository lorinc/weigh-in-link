document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('sprintForm');
    const titleInput = document.getElementById('title');
    const welcomeInput = document.getElementById('welcome_message');
    const startsAtInput = document.getElementById('starts_at');
    const endsAtInput = document.getElementById('ends_at');
    const submitBtn = document.getElementById('submitBtn');
    const errorMessage = document.getElementById('errorMessage');
    const datePreview = document.getElementById('datePreview');

    const titleCounter = document.getElementById('titleCounter');
    const welcomeCounter = document.getElementById('welcomeCounter');

    titleInput.addEventListener('input', function() {
        titleCounter.textContent = `${this.value.length}/100`;
    });

    welcomeInput.addEventListener('input', function() {
        welcomeCounter.textContent = `${this.value.length}/500`;
    });

    function calculateDates() {
        const now = new Date();
        const selectedDuration = parseInt(document.querySelector('input[name="duration"]:checked').value);
        
        const startDate = now;
        const endDate = new Date(now.getTime() + (selectedDuration * 24 * 60 * 60 * 1000));
        
        startsAtInput.value = startDate.toISOString();
        endsAtInput.value = endDate.toISOString();
        
        const formatOptions = { 
            month: 'short', 
            day: 'numeric', 
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        };
        
        const startStr = startDate.toLocaleString('en-US', formatOptions);
        const endStr = endDate.toLocaleString('en-US', formatOptions);
        
        datePreview.textContent = `Starts: ${startStr} → Ends: ${endStr}`;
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

        const formData = {
            title: titleInput.value.trim(),
            welcome_message: welcomeInput.value.trim(),
            starts_at: new Date(startsAtInput.value).toISOString(),
            ends_at: new Date(endsAtInput.value).toISOString(),
            support_budget: parseInt(document.getElementById('support_budget').value),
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
