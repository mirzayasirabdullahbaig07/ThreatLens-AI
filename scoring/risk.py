"""Score = sum of indicator points, capped at 100. It is not a probability."""
def assess(findings):
    score = min(100, sum(f["points"] for f in findings))
    level = "High Risk" if score >= 60 else "Suspicious" if score >= 30 else "Low Risk"
    return score, level

def actions(level):
    return {"High Risk": ["Do not open the link.", "Report it to your security team.",
                          "If you entered a password, change it from a trusted device."],
            "Suspicious": ["Verify with the sender through a separate channel.", "Type the official address yourself."],
            "Low Risk": ["Stay cautious: no strong indicators is not a guarantee of safety."]}[level]
