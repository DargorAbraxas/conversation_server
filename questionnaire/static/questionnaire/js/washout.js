function main() {
    let remaining = 30;
    let hasClicked = false;

    const btn = document.getElementById("washout_button");
    btn.disabled = true;

    btn.onclick = async () => {
        if (hasClicked) return;
        hasClicked = true;

        try {
            await fetch("/advance_phase/");
        } finally {
            window.location.reload(); // next model
        }
    };

    const interval = setInterval(() => {
        remaining--;
        btn.textContent = `Continue (${remaining})`;

        if (remaining <= 0) {
            clearInterval(interval);
            btn.disabled = false;
            btn.textContent = "Continue";
        }
    }, 1000);
}

main();
