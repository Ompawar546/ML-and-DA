import React, { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import "./styles/Navbar.css";

function Navbar() {
  const [isOpen, setIsOpen] = useState(false);
  const location = useLocation();

  const toggleMenu = () => {
    setIsOpen(!isOpen);
  };

  const closeMenu = () => {
    setIsOpen(false);
  };

  const isActive = (path) => {
    return location.pathname === path ? 'active' : '';
  };

  return (
    <nav className="navbar">
      <div className="navbar-logo">E-Commerce Analytics</div>
      
      <button 
        className={`navbar-toggle ${isOpen ? 'active' : ''}`}
        onClick={toggleMenu}
        aria-label="Toggle menu"
      >
        <span></span>
        <span></span>
        <span></span>
      </button>

      <ul className={`navbar-links ${isOpen ? 'active' : ''}`}>
        <li>
          <Link 
            to="/" 
            className={isActive('/')}
            onClick={closeMenu}
          >
            Dashboard
          </Link>
        </li>
        <li>
          <Link 
            to="/forecast" 
            className={isActive('/forecast')}
            onClick={closeMenu}
          >
            Forecast
          </Link>
        </li>
        <li>
          <Link 
            to="/clusters" 
            className={isActive('/clusters')}
            onClick={closeMenu}
          >
            Clusters
          </Link>
        </li>
        <li>
          <Link 
            to="/recommend" 
            className={isActive('/recommend')}
            onClick={closeMenu}
          >
            Recommend
          </Link>
        </li>
      </ul>
    </nav>
  );
}

export default Navbar;