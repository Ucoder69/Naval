STYLE_SHEET = """
    QMainWindow, QWidget#landingPage, QWidget#chatPage, QWidget#hostsPage, UsernameDialog {
        background: qradialgradient(
            cx: 0.5, cy: 0.5, radius: 0.8,
            fx: 0.5, fy: 0.5,
            stop: 0 #0d0b5e,
            stop: 0.6 #050336,
            stop: 1.0 #02011a
        );
    }

    /* Version, Footer & Status Labels */
    QLabel#metaLabel {
        color: rgba(255, 255, 255, 0.6);
        font-family: 'Righteous', 'Segoe UI', sans-serif;
        font-size: 18px;
        font-weight: bold;
    }

    /* Main Title "Naval" */
    QLabel#titleLabel {
        color: #ffffff;
        font-family: 'Righteous', 'Impact', sans-serif;
        font-size: 150px;
        letter-spacing: 4px;
    }

    /* Small Title for Chat Header */
    QLabel#smallTitle {
        color: #ffffff;
        font-family: 'Righteous', 'Impact', sans-serif;
        font-size: 42px;
        letter-spacing: 2px;
    }

    /* Dialog Title "Name:" */
    QLabel#dialogTitleLabel {
        color: #ffffff;
        font-family: 'Righteous', sans-serif;
        font-size: 36px;
    }

    /* Dialog Text Input Box */
    QLineEdit#dialogInput {
        background-color: #3b3b4f;
        border: none;
        border-radius: 25px;
        color: #ffffff;
        font-size: 24px;
        padding: 15px 25px;
    }

    /* Pill Action Buttons */
    QPushButton.actionButton {
        background-color: #e2e8f0;
        color: #000000;
        font-family: 'Righteous', 'Arial Black', sans-serif;
        font-size: 54px;
        font-weight: bold;
        border-radius: 50px;
        padding: 15px 40px;
        min-width: 250px;
        min-height: 80px;
    }
    QPushButton.actionButton:hover { background-color: #ffffff; }
    QPushButton.actionButton:pressed { background-color: #cbd5e1; }

    /* Dialog Pill Buttons (Cancel / Accept) */
    QPushButton.dialogButton {
        background-color: #3b3b4f;
        color: #e2e8f0;
        font-family: 'Righteous', sans-serif;
        font-size: 28px;
        font-weight: bold;
        border-radius: 30px;
        padding: 10px 30px;
        min-width: 160px;
        min-height: 50px;
    }
    QPushButton.dialogButton:hover {
        background-color: #4a4969;
        color: #ffffff;
    }
    QPushButton.dialogButton:pressed {
        background-color: #2d2d3d;
    }

    /* Top Settings Gear Button */
    QPushButton#settingsButton {
        background-color: #ffffff;
        color: #000000;
        border-radius: 25px;
        font-size: 24px;
        font-weight: bold;
        min-width: 50px;
        max-width: 50px;
        min-height: 50px;
        max-height: 50px;
    }
    QPushButton#settingsButton:hover { background-color: #e2e8f0; }

    /* Chat Log Display Area */
    QTextEdit#chatDisplay {
        background-color: rgba(59, 59, 79, 0.7);
        border: none;
        border-radius: 25px;
        color: #ffffff;
        font-size: 18px;
        padding: 20px;
    }

    /* Host List */
    QListWidget#hostList {
        background-color: rgba(59, 59, 79, 0.7);
        border: none;
        border-radius: 25px;
        color: #ffffff;
        font-size: 24px;
        padding: 20px;
    }
    QListWidget#hostList::item { padding: 15px; }
    QListWidget#hostList::item:hover { background-color: #4a4969; }

    QComboBox#modeBox {
        background-color: #3b3b4f;
        color: #ffffff;
        border-radius: 12px;
        padding: 8px 16px;
        font-size: 16px;
    }
    QProgressBar {
        background-color: #1a1842;
        border: none;
        border-radius: 10px;
        color: #ffffff;
        text-align: center;
        min-height: 22px;
    }
    QProgressBar::chunk { background-color: #4a4969; border-radius: 10px; }

    /* Chat Input Bar Container */
    QWidget#chatInputContainer {
        background-color: #1a1842;
        border-radius: 35px;
        border: 1px solid rgba(255, 255, 255, 0.15);
    }

    QLineEdit#messageInput {
        background: transparent;
        border: none;
        color: #ffffff;
        font-size: 20px;
        padding-left: 15px;
    }

    QPushButton#circleBtn {
        background-color: #4a4969;
        color: #ffffff;
        border-radius: 25px;
        min-width: 50px;
        max-width: 50px;
        min-height: 50px;
        max-height: 50px;
        font-weight: bold;
        font-size: 20px;
    }
    QPushButton#circleBtn:hover { background-color: #5d5c82; }
"""
