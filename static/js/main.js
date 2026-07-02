document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('email-form');
    const progressContainer = document.getElementById('progress-container');
    const fileInput = document.getElementById('attachment');
    const fileNameDisplay = document.getElementById('file-name');
    const submitBtn = document.getElementById('submit-btn');
    const mainSpinner = document.getElementById('main-spinner');
    const newJobBtn = document.getElementById('new-job-btn');

    // Tabs elements
    const tabsNav = document.getElementById('tabs-nav');
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    const nextBtns = document.querySelectorAll('.next-btn');
    const prevBtns = document.querySelectorAll('.prev-btn');

    // Review elements
    const reviewSender = document.getElementById('review-sender');
    const reviewSubject = document.getElementById('review-subject');
    const reviewCount = document.getElementById('review-count');

    // Test Email elements
    const testEmailBtn = document.getElementById('test-email-btn');
    const testLoader = document.getElementById('test-loader');
    const testMsg = document.getElementById('test-email-msg');

    let pollInterval = null;

    // File Input
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            fileNameDisplay.textContent = e.target.files[0].name;
        } else {
            fileNameDisplay.textContent = 'No file chosen';
        }
    });

    // Tab Navigation Logic
    function switchTab(tabId) {
        // Hide all tabs
        tabContents.forEach(content => content.classList.remove('active'));
        tabBtns.forEach(btn => btn.classList.remove('active'));

        // Show target tab
        document.getElementById(tabId).classList.add('active');
        document.querySelector(`[data-tab="${tabId}"]`).classList.add('active');

        if (tabId === 'tab-review') {
            updateReviewTab();
        }
    }

    function validateCurrentTab() {
        const activeTab = document.querySelector('.tab-content.active');
        if (!activeTab) return true;

        const inputs = activeTab.querySelectorAll('input, textarea, select');
        let isValid = true;
        for (let input of inputs) {
            if (!input.checkValidity()) {
                input.reportValidity();
                isValid = false;
                break;
            }
        }
        return isValid;
    }

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            if (validateCurrentTab()) {
                switchTab(btn.dataset.tab);
            }
        });
    });

    nextBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            if (validateCurrentTab()) {
                switchTab(btn.dataset.next);
            }
        });
    });

    prevBtns.forEach(btn => {
        btn.addEventListener('click', () => switchTab(btn.dataset.prev));
    });

    // Extract emails on client side for review count
    function extractEmails(text) {
        const regex = /[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/g;
        const found = text.match(regex);
        if (!found) return [];
        return [...new Set(found)];
    }

    function updateReviewTab() {
        const username = document.getElementById('username').value;
        const subject = document.getElementById('subject').value;
        const emailsText = document.getElementById('emails_text').value;

        reviewSender.textContent = username || '-';
        reviewSubject.textContent = subject || '-';

        const validEmails = extractEmails(emailsText);
        reviewCount.textContent = validEmails.length;
    }

    function validateEntireForm() {
        if (form.checkValidity()) return true;

        const inputs = form.querySelectorAll('input, textarea, select');
        for (let input of inputs) {
            if (!input.checkValidity()) {
                const parentTab = input.closest('.tab-content');
                if (parentTab) {
                    switchTab(parentTab.id);
                }
                input.reportValidity();
                return false;
            }
        }
        return false;
    }

    // Test Email Button Logic
    testEmailBtn.addEventListener('click', async () => {
        if (!validateEntireForm()) {
            return;
        }

        const formData = new FormData(form);

        testEmailBtn.classList.add('hidden');
        testLoader.classList.remove('hidden');
        testMsg.classList.add('hidden');
        testMsg.className = 'test-msg';

        try {
            const response = await fetch('/test-email', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to send test email');
            }

            testMsg.textContent = data.message;
            testMsg.classList.add('success');
        } catch (error) {
            testMsg.textContent = `Error: ${error.message}`;
            testMsg.classList.add('error');
        } finally {
            testMsg.classList.remove('hidden');
            testLoader.classList.add('hidden');
            testEmailBtn.classList.remove('hidden');
        }
    });

    // Final Form Submission (Bulk Send)
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        if (!validateEntireForm()) {
            return;
        }

        submitBtn.disabled = true;
        submitBtn.querySelector('.btn-text').textContent = 'Starting...';
        mainSpinner.classList.remove('hidden');

        const formData = new FormData(form);

        try {
            const response = await fetch('/send', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Something went wrong');
            }

            // Transition to progress view
            tabsNav.classList.add('hidden');
            form.classList.add('hidden');
            progressContainer.classList.remove('hidden');

            // Start polling
            startPolling(data.job_id);

        } catch (error) {
            alert(`Error: ${error.message}`);
            submitBtn.disabled = false;
            submitBtn.querySelector('.btn-text').textContent = 'Confirm & Start Bulk Sending';
            mainSpinner.classList.add('hidden');
        }
    });

    function startPolling(jobId) {
        pollInterval = setInterval(async () => {
            try {
                const response = await fetch(`/status/${jobId}`);
                if (!response.ok) return;

                const data = await response.json();
                updateProgressUI(data);

                if (data.status === 'completed') {
                    clearInterval(pollInterval);
                    newJobBtn.classList.remove('hidden');
                }
            } catch (error) {
                console.error("Polling error:", error);
            }
        }, 1000);
    }

    function updateProgressUI(data) {
        const total = data.total_emails;
        const sent = data.sent_emails;
        const failed = data.failed_emails;
        const processed = sent + failed;
        const pending = total - processed;
        const percentage = total === 0 ? 0 : Math.round((processed / total) * 100);

        document.getElementById('progress-fill').style.width = `${percentage}%`;
        document.getElementById('progress-text').textContent = `${processed} / ${total}`;

        document.getElementById('stat-pending').textContent = pending;
        document.getElementById('stat-sent').textContent = sent;
        document.getElementById('stat-failed').textContent = failed;

        const listContainer = document.getElementById('email-list');
        listContainer.innerHTML = '';

        data.emails.forEach(email => {
            const li = document.createElement('li');
            li.className = 'email-item';

            const emailText = document.createElement('div');
            emailText.innerHTML = `<strong>${email.email_address}</strong>`;

            if (email.error_message) {
                const errorText = document.createElement('div');
                errorText.className = 'error-text';
                errorText.textContent = email.error_message;
                emailText.appendChild(errorText);
            }

            const statusBadge = document.createElement('div');
            statusBadge.className = `status-badge status-${email.status}`;
            statusBadge.textContent = email.status;

            li.appendChild(emailText);
            li.appendChild(statusBadge);

            listContainer.appendChild(li);
        });
    }

    newJobBtn.addEventListener('click', () => {
        form.reset();
        fileNameDisplay.textContent = 'No file chosen';
        submitBtn.disabled = false;
        submitBtn.querySelector('.btn-text').textContent = 'Confirm & Start Bulk Sending';
        mainSpinner.classList.add('hidden');
        testMsg.classList.add('hidden');

        progressContainer.classList.add('hidden');
        newJobBtn.classList.add('hidden');
        tabsNav.classList.remove('hidden');
        form.classList.remove('hidden');

        // Go back to Setup tab
        switchTab('tab-setup');

        document.getElementById('progress-fill').style.width = '0%';
        document.getElementById('progress-text').textContent = '0 / 0';
        document.getElementById('stat-pending').textContent = '0';
        document.getElementById('stat-sent').textContent = '0';
        document.getElementById('stat-failed').textContent = '0';
        document.getElementById('email-list').innerHTML = '';
    });
});
