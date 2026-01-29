document.addEventListener('DOMContentLoaded', () => {
    const container = document.getElementById('events-container');

    function fetchEvents() {
        fetch('/webhook/events')
            .then(response => response.json())
            .then(data => {
                if (data.length === 0) {
                    container.innerHTML = '<p>No events found.</p>';
                    return;
                }

                let html = '';
                data.forEach(event => {
                    const date = new Date(event.timestamp);

                    // Function to format date as "1st April 2023 - 2:00 PM UTC"
                    const formatDate = (date) => {
                        const day = date.getUTCDate();
                        const suffix = (day) => {
                            if (day > 3 && day < 21) return 'th';
                            switch (day % 10) {
                                case 1: return "st";
                                case 2: return "nd";
                                case 3: return "rd";
                                default: return "th";
                            }
                        };

                        const months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
                        const month = months[date.getUTCMonth()];
                        const year = date.getUTCFullYear();

                        let hours = date.getUTCHours();
                        const minutes = date.getUTCMinutes().toString().padStart(2, '0');
                        const ampm = hours >= 12 ? 'PM' : 'AM';
                        hours = hours % 12;
                        hours = hours ? hours : 12; // the hour '0' should be '12'

                        return `${day}${suffix(day)} ${month} ${year} - ${hours}:${minutes} ${ampm} UTC`;
                    };

                    const timestampStr = formatDate(date);

                    let message = "";
                    if (event.action === "PUSH") {
                        message = `${event.author} pushed to ${event.to_branch} on ${timestampStr}`;
                    } else if (event.action === "PULL_REQUEST") {
                        message = `${event.author} submitted a pull request from ${event.from_branch} to ${event.to_branch} on ${timestampStr}`;
                    } else if (event.action === "MERGE") {
                        message = `${event.author} merged branch ${event.from_branch} to ${event.to_branch} on ${timestampStr}`;
                    } else {
                        message = `Unknown action by ${event.author} on ${timestampStr}`;
                    }

                    html += `
                        <div class="event-card">
                            <div class="event-header">
                                <span class="tag ${event.action}">${event.action}</span>
                            </div>
                            <div class="event-message">
                                "${message}"
                            </div>
                        </div>
                    `;
                });
                container.innerHTML = html;
            })
            .catch(error => {
                console.error('Error fetching events:', error);
                container.innerHTML = '<p style="color:red">Error loading events.</p>';
            });
    }

    // Initial fetch
    fetchEvents();

    // Poll every 15 seconds
    setInterval(fetchEvents, 15000);
});
