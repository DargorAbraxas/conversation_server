function main() {
    let playButton = document.getElementById("recordButton_back");

    let audio = new Audio();

    function playAudio(url) {
        audio.pause();
        audio = new Audio(url);
        audio.play();
    }

    document.getElementById("ranking-form").addEventListener("submit", function (e) {
        const selects = document.querySelectorAll("select");
        const values = Array.from(selects).map(s => s.value);

        if (new Set(values).size !== values.length) {
            e.preventDefault();
            alert("Each answer must have a unique rank.");
        }
    });
}

document.getElementById("ranking-form").addEventListener("submit", function (e) {
    const selects = document.querySelectorAll("select");
    const values = Array.from(selects).map(s => s.value);

    if (new Set(values).size !== values.length) {
        e.preventDefault();
        alert("Each answer must have a unique rank.");
    }
});

let audio = new Audio();

function playAudio(url) {
    audio.pause();
    audio = new Audio(url);
    audio.play();
}


// main();
