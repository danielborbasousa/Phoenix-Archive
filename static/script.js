document.addEventListener('DOMContentLoaded', () => {
    initLibrary();
    initMouseTrail(); // Mantém o rastro do mouse mágico
});

// Variável para guardar os livros decorativos e impedir que a estante lote demais
let maxBooksPerShelf = 25;

async function initLibrary() {
    const wall = document.getElementById('libraryWall');
    const rows = 3; 

    // 1. Cria as prateleiras
    for(let i=0; i<rows; i++) {
        let row = document.createElement('div');
        row.className = 'shelf-row';
        row.id = `row-${i}`;
        wall.appendChild(row);
    }

    // 2. Busca e coloca os LIVROS REAIS (PDFs)
    try {
        const response = await fetch('/api/books');
        const realBooks = await response.json();
        
        realBooks.forEach((bookData, index) => {
            const rowIndex = index % rows; 
            const targetRow = document.getElementById(`row-${rowIndex}`);
            // true = é um livro real
            createBook(targetRow, bookData, true); 
        });

    } catch (error) {
        console.error("Erro ao carregar livros reais:", error);
    }

    // 3. Enche os buracos com LIVROS MÁGICOS (Decorativos)
    // Isso garante que a estante pareça cheia mesmo com poucos PDFs
    for(let i=0; i<rows; i++) {
        const row = document.getElementById(`row-${i}`);
        // Preenche até ter pelo menos uns 10 livros por prateleira
        while(row.children.length < 15) {
            createBook(row, null, false);
        }
    }

    // 4. Inicia o CICLO DE VIDA (Animação)
    // Adiciona e remove apenas livros MÁGICOS, nunca os reais
    setInterval(() => {
        const randomRowIndex = Math.floor(Math.random() * rows);
        const randomRow = document.getElementById(`row-${randomRowIndex}`);
        
        // Decide se adiciona ou remove
        const action = Math.random() > 0.4 ? 'add' : 'remove';
        
        if(action === 'add') {
            if(randomRow.children.length < maxBooksPerShelf) {
                createBook(randomRow, null, false, true); // true = animar entrada
            }
        } else {
            removeMagicBook(randomRow);
        }
    }, 1000); 
}

// Função Unificada para criar livros
function createBook(row, data, isReal, animate=false) {
    const book = document.createElement('a'); // Agora é um link <a>
    book.className = 'book';
    
    // Altura e visual aleatório
    const height = Math.floor(Math.random() * (95 - 70) + 70);
    book.style.height = `${height}%`;
    const colors = ['#4a0404', '#2b1d16', '#0f0f0f', '#5e4b35', '#1a237e', '#212121'];
    book.style.background = colors[Math.floor(Math.random() * colors.length)];

    if (isReal && data) {
        // --- CONFIGURAÇÃO DO LIVRO REAL ---
        book.classList.add('real-book'); // Marca para não ser deletado
        book.href = `/view_document/${data.id}`; // Abre o PDF
        book.title = `Dossiê: ${data.title}`; // Mostra o nome
        book.style.borderBottom = "4px solid #c5a059"; // Detalhe dourado embaixo pra destacar
        book.style.zIndex = "10"; // Fica levemente à frente
    } else {
        // --- CONFIGURAÇÃO DO LIVRO MÁGICO ---
        book.classList.add('magic-book');
        book.href = "#"; // Não leva a lugar nenhum
        book.style.opacity = "0.9";
        book.style.cursor = "default"; // Mouse não vira mãozinha
        book.title = "Volume Arcano (Indecifrável)";
        
        // Opcional: Clique no livro mágico leva ao upload?
        // book.onclick = () => window.location.href = '/upload';
    }

    if(animate) {
        book.classList.add('placing');
    }
    
    row.appendChild(book);
}

// Remove apenas livros que NÃO SÃO reais
function removeMagicBook(row) {
    // Seleciona apenas livros com a classe 'magic-book'
    const magicBooks = row.querySelectorAll('.magic-book');
    
    if(magicBooks.length === 0) return; // Se só tem livro real, não faz nada

    const bookToRemove = magicBooks[Math.floor(Math.random() * magicBooks.length)];

    bookToRemove.classList.remove('placing');
    bookToRemove.classList.add('removing');
    
    setTimeout(() => {
        if(bookToRemove.parentNode) bookToRemove.parentNode.removeChild(bookToRemove);
    }, 550);
}

// Mantendo o rastro do mouse (opcional, se quiser remover apague daqui pra baixo)
function initMouseTrail() {
    document.addEventListener('mousemove', function(e) {
        if(Math.random() > 0.7) return; 
        const spark = document.createElement('div');
        spark.style.position = 'absolute';
        spark.style.left = e.pageX + 'px';
        spark.style.top = e.pageY + 'px';
        spark.style.width = '3px';
        spark.style.height = '3px';
        spark.style.background = '#c5a059';
        spark.style.borderRadius = '50%';
        spark.style.pointerEvents = 'none';
        spark.style.transition = 'all 1s ease-out';
        spark.style.zIndex = '9999';
        document.body.appendChild(spark);
        
        requestAnimationFrame(() => {
            spark.style.transform = `translate(${Math.random()*20-10}px, ${Math.random()*20+20}px)`;
            spark.style.opacity = '0';
        });
        setTimeout(() => spark.remove(), 1000);
    });
}