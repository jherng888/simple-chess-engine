let initialFen = window.initialFen || 'start';
let game = new Chess(initialFen);

// Initialise the chessboard
let boardOptions = {
    position: initialFen,
    draggable: true,
    pieceTheme: 'https://chessboardjs.com/img/chesspieces/wikipedia/{piece}.png',
    onDrop: handleMove,
    onSnapEnd: onSnapEnd
};

if (window.humanColor === 'black') {
    boardOptions.orientation = 'black';
} else {
    boardOptions.orientation = 'white';
}

let board = Chessboard('board', boardOptions);

function onSnapEnd() {
    board.position(game.fen(), false);
}

// Function to handle the move made by the player
function handleMove(source, target) {
    let move = game.move({
        from: source,
        to: target,
        promotion: 'q'
    });

    if (move === null) {
        return 'snapback';
    }

    document.getElementById('status').innerText = "You played: " + move.san;

    let uciMove = move.from + move.to;
    if (move.promotion) {
         // append 'q' as queen when it's actually a promotion
        uciMove += move.promotion;  
    }

    fetch('/move', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            move: uciMove
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            document.getElementById('status').innerText = "Error: " + data.error;
            game.undo();
            board.position(game.fen());
            return;
        }

        game.load(data.fen);           
        board.position(data.fen);      

        if (data.gameOver) {
            document.getElementById('status').innerText = "Game over! Result: " + data.result +
                (data.eloChange !== undefined ? " (Elo change: " + data.eloChange + ")" : "");
            return;
        }

        document.getElementById('status').innerText = "Bot played: " + data.botMove;
        document.getElementById('explanation').innerText = data.explanation;
    })
    .catch(error => {
        document.getElementById('status').innerText = "Network error: " + error;
        game.undo();
        board.position(game.fen());
    });
}
//data is used to update the board and display the bot's move and explanation.
//data is output from the server  