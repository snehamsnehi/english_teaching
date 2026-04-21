import React, { useState, useRef } from "react";

function App() {
  const [recording, setRecording] = useState(false);
  const [responseData, setResponseData] = useState(null);

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  const startRecording = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const mediaRecorder = new MediaRecorder(stream);

    audioChunksRef.current = [];
    mediaRecorderRef.current = mediaRecorder;

    mediaRecorder.ondataavailable = (event) => {
      audioChunksRef.current.push(event.data);
    };

    mediaRecorder.onstop = async () => {
      const audioBlob = new Blob(audioChunksRef.current, {
        type: "audio/wav",
      });

      sendAudio(audioBlob);
    };

    mediaRecorder.start();
    setRecording(true);
  };

  const stopRecording = () => {
    mediaRecorderRef.current.stop();
    setRecording(false);
  };

  const sendAudio = async (audioBlob) => {
    const formData = new FormData();
    formData.append("file", audioBlob, "recording.wav");

    const response = await fetch("http://127.0.0.1:8000/talk", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();
    setResponseData(data);

    // 🔊 play audio
    const audio = new Audio(data.audio_url);
    audio.play();
  };

  return (
    <div style={{ textAlign: "center", marginTop: "50px" }}>
      <h1>AI English Coach 🎤</h1>

      {!recording ? (
        <button onClick={startRecording}>Start Speaking</button>
      ) : (
        <button onClick={stopRecording}>Stop</button>
      )}

      {responseData && (
        <div style={{ marginTop: "30px" }}>
          <h3>🗣 You said:</h3>
          <p>{responseData.user_text}</p>

          <h3>🤖 AI Reply:</h3>
          <p>{responseData.reply}</p>

          <audio controls src={responseData.audio_url}></audio>
        </div>
      )}
    </div>
  );
}

export default App;