import React from "react";
import "./styles/EdaCards.css";

function EdaCards({ title, value }) {
  return (
    <div className="eda-card">
      <h3 className="eda-card-title">{title}</h3>
      <p className="eda-card-value">{value}</p>
    </div>
  );
}

export default EdaCards;
