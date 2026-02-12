
function main() {
    URL = window.URL
    let voiceRecorder

    const protocol = window.location.protocol === "https:" ? "wss" : "ws";

    console.log(protocol)

    const chatSocket = new WebSocket(
    `${protocol}://${window.location.host}/test`
    );

    const answerImage = document.getElementById("answer-gif");

    // Pass the path parameter to the backend
    window.onload = function() {
        // Get microphone permission
        navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {
            stream.getAudioTracks()[0].stop();
        }).catch(err => {
            console.log(err)
        })
    }

    // Resume timer on refresh
    window.addEventListener("load", () => {
        startOrResumeExperiment();
    });

    // Turn counter
    // let turnCounter = 4;

    // Buttons
    let recordButton = document.getElementById("recordButton_back");

    // Events
    recordButton.addEventListener("click", startRecording);

    chatSocket.onclose = function(e) {
        console.error('Chat socket closed unexpectedly');
    };


    let timerInterval = null;
    let experimentStarted = false;

    async function startOrResumeExperiment() {
        const res = await fetch("/start_experiment/");
        const data = await res.json();

        const expiresAt = new Date(data.expires_at);
        startCountdown(expiresAt);
    }

    function startCountdown(expiresAt) {
    const timerEl = document.getElementById("timer");
    
        function update() {
            const now = new Date();
            const remainingMs = expiresAt - now;

            if (remainingMs <= 0) {
                clearInterval(timerInterval);
                timerEl.textContent = "00:00";

                recordButton.textContent = "Continue →";
                recordButton.onclick = async () => {
                    recordButton.remove();
                    await fetch("/advance_phase/");
                    window.location.reload(); // same URL, next model
                };

                return;
            }

            const totalSeconds = Math.floor(remainingMs / 1000);
            const minutes = Math.floor(totalSeconds / 60);
            const seconds = totalSeconds % 60;

            timerEl.textContent =
            `${minutes}:${seconds.toString().padStart(2, "0")}`;
        }

        update();
        timerInterval = setInterval(update, 1000);
    }

    // Handler functions
    async function startRecording() {
        if (!experimentStarted) {
            experimentStarted = true;
            startOrResumeExperiment();
        }

        ////////////////////////////////////////////
        // For audio
        const timeSlice = 2000; // This is 2 seconds
        recordButton.disabled = true;
        recordButton.classList.add("recording");
        recordButton.textContent = "Recording";

        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            voiceRecorder = new RecordRTCPromisesHandler(stream, {
                type: 'audio',
                mimeType: 'audio/wav',
                recorderType: RecordRTC.StereoAudioRecorder,
                timeSlice: 1000,
                numberOfAudioChannels: 1,
                desiredSampRate: 16000,
                ondataavailable: (e) => {
                    chatSocket.send(e);
                }
            });
            await voiceRecorder.startRecording();
        } catch (err) {
            console.log(err);
        }
    }

    //
    
    //

    // function startRecording() {
    //     fetch("/start-experiment/", {
    //         method: "POST",
    //         headers: {
    //             "X-CSRFToken": "{{ csrf_token }}"
    //         }
    //     }).then(res => {
    //         remainingTime  = res.json().remaining_time;
    //     })

    //     const timeSlice = 2000; // This is 2 seconds
    //     recordButton.disabled = true;
    //     navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {
    //         micStream = stream
    //         voiceRecorder = new RecordRTCPromisesHandler(stream, {
    //             type: 'audio',
    //             mimeType: 'audio/wav',
    //             recorderType: RecordRTC.StereoAudioRecorder,
    //             timeSlice: 1000,
    //             numberOfAudioChannels: 1,
    //             desiredSampRate: 16000,
    //             ondataavailable: (e) => {
    //                 console.log("New data")
    //                 chatSocket.send(e);
    //             }
    //         });
            
    //         voiceRecorder.startRecording();
    //         console.log("STARTED")

    //     }).catch(err => {
    //         console.log(err);
    //     })
    // }

    function stopRecording() {        
        voiceRecorder.stopRecording();        
        recordButton.classList.remove("recording");
        recordButton.textContent = "Start Recording";


        // micStream.stop();
        // turnCounter -= 1;
        // document.getElementById("turns").innerHTML = turnCounter;
        // if (turnCounter <= 0) {
        //     document.getElementById("turns").parentElement.remove();
        // }  

        // For transcript
        const userOutField = document.getElementById("userText");
        userOutField.innerHTML = ""
        showLoadingUser()

        // For bot
        const botOutField = document.getElementById("botText");
        botOutField.innerHTML = "";
        showLoadingBot()
    }

    function showLoadingUser() {
        if(window.getComputedStyle(document.getElementById("loadingImageUser")).display == "none") {
            document.getElementById("loadingImageUser").style.display = "block"; 
        }
    }

    function hideLoadingUser() {
        if(document.getElementById("loadingImageUser").style.display == "block") { 
            document.getElementById("loadingImageUser").style.display = "none"; 
        }
    }

    function showLoadingBot() {
        if(window.getComputedStyle(document.getElementById("loadingImage")).display == "none") {
            document.getElementById("loadingImage").style.display = "block"; 
        }
    }

    function hideLoadingBot() {
        if(document.getElementById("loadingImage").style.display == "block") { 
            document.getElementById("loadingImage").style.display = "none"; 
        }
    }
    
    // Using websockets
    // This is needed to keep the connection open to receive the audio files as soon as they are created
    // and to show the sentences one by one 
    let audioFiles = []
    let isQuiet = true
    const audio = new Audio();

    // Store the responses
    let botResponse = []

    chatSocket.onmessage = function(e) {
        if (e.data instanceof Blob) {
            audioFiles.push(e.data);
            playQueued()
        } else {
            const data = JSON.parse(e.data);
            if (data.type === "turn_off") {
                stopRecording();
            };
            if (data.type === "transcription") {
                showUserTranscript(data.message);
            };
            if (data.type === "response") {
                botResponse.push({message: data.message, turn_end: data.turn_end});
            };
            if (data.type === "conversation_end") {
                endConversation();
            };
        }        
    }

    function showUserTranscript(transcription) {
        hideLoadingUser()
        const outField = document.getElementById("userText")
        outField.innerHTML = transcription
        showBotResponse({message:"", turn_end:false})
    }


    function showBotResponse(response) {
        const botOutField = document.getElementById("botText");
        botOutField.innerHTML += response.message + " ";
        botOutField.appendChild(answerImage)
        answerImage.hidden = true;
        if (!response.turn_end) {
            answerImage.hidden = false;
        }
        if (response.message === "") {
            botOutField.innerHTML = "";
            showLoadingBot()
        } else {
            hideLoadingBot()
            recordButton.disabled = false
        }
    }
    
    
    function playQueued() {
        if (audioFiles.length && isQuiet) {
            let audioFile = audioFiles.shift()
            play_audio(audioFile);
        }
    }
    
    function play_audio(data) {
        isQuiet = false
        const blob = new Blob([data])
        const url = URL.createObjectURL(blob);
        audio.src = url;
        audio.play();
        audio.onplay = () => {
            let response = botResponse.shift()
            showBotResponse(response)
        }
        audio.onended = () => {
            isQuiet = true
            playQueued()
            answerImage.hidden = true;
        }
    }

    function endConversation() {
        recordButton.remove()

        let conversationButtonsDiv = document.getElementById("conversationButtons");
        let nextTag = document.createElement('a');
        nextTag.setAttribute('href',"/options");
        nextTag.innerText = "Continue";
        nextTag.id = "next_button"
        nextTag.className = "recordButton modeButton"
        conversationButtonsDiv.appendChild(nextTag);
        chatSocket.close();
    }
}

main();
