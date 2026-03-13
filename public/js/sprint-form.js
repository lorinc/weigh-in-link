document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('sprintForm');
    const titleInput = document.getElementById('title');
    const welcomeInput = document.getElementById('welcome_message');
    const startsAtInput = document.getElementById('starts_at');
    const endsAtInput = document.getElementById('ends_at');
    const submitBtn = document.getElementById('submitBtn');
    const errorMessage = document.getElementById('errorMessage');
    const dateError = document.getElementById('dateError');

    const titleCounter = document.getElementById('titleCounter');
    const welcomeCounter = document.getElementById('welcomeCounter');

    titleInput.addEventListener('input', function() {
        titleCounter.textContent = `${this.value.length}/100`;
    });

    welcomeInput.addEventListener('input', function() {
        welcomeCounter.textContent = `${this.value.length}/500`;
    });

    function setMinDateTime() {
        const now = new Date();
        now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
        const minDateTime = now.toISOString().slice(0, 16);
        startsAtInput.min = minDateTime;
    }

    setMinDateTime();

    function validateDates() {
        const startDate = new Date(startsAtInput.value);
        const endDate = new Date(endsAtInput.value);
        const now = new Date();

        if (startsAtInput.value && startDate < now) {
            dateError.textContent = 'Start date must be in the future or now';
            dateError.classList.remove('hidden');
            return false;
        }

        if (startsAtInput.value && endsAtInput.value && endDate <= startDate) {
            dateError.textContent = 'End date must be after start date';
            dateError.classList.remove('hidden');
            return false;
        }

        dateError.classList.add('hidden');
        return true;
    }

    startsAtInput.addEventListener('change', validateDates);
    endsAtInput.addEventListener('change', validateDates);

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        if (!validateDates()) {
            return;
        }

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
