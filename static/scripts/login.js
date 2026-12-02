var time = "Good ";
const currentTime = (new Date()).getHours();

if (5 <= currentTime && currentTime < 11) {
    time += "morning";
} else if (11 <= currentTime && currentTime < 17) {
    time += "afternoon";
} else {
    time += "evening";
}

document.getElementById("time").innerHTML = time;
