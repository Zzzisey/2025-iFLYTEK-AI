"use client"

import React from 'react';

const VoiceWaveform = () => {
  return (
    <>
      <style jsx>{`
        .waveform {
          display: flex;
          align-items: center;
          justify-content: center;
          height: 80px; /* 增加高度 */
          gap: 6px; /* 增加间距 */
        }
        .waveform-bar {
          width: 6px; /* 增加宽度 */
          border-radius: 3px;
          background-color: #4f46e5; /* indigo-600 */
          animation: wave 1.2s ease-in-out infinite;
        }
        .waveform-bar:nth-child(1) { animation-delay: 0s; }
        .waveform-bar:nth-child(2) { animation-delay: 0.1s; }
        .waveform-bar:nth-child(3) { animation-delay: 0.2s; }
        .waveform-bar:nth-child(4) { animation-delay: 0.3s; }
        .waveform-bar:nth-child(5) { animation-delay: 0.4s; }

        @keyframes wave {
          0%, 100% { height: 10px; }
          50% { height: 70px; }
        }
      `}</style>
      <div className="waveform">
        <div className="waveform-bar"></div>
        <div className="waveform-bar"></div>
        <div className="waveform-bar"></div>
        <div className="waveform-bar"></div>
        <div className="waveform-bar"></div>
        <div className="waveform-bar"></div>
        <div className="waveform-bar"></div>
      </div>
    </>
  );
};

export default VoiceWaveform;
