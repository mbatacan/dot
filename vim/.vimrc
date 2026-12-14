"""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
"
"               ██╗   ██╗██╗███╗   ███╗██████╗  ██████╗
"               ██║   ██║██║████╗ ████║██╔══██╗██╔════╝
"               ██║   ██║██║██╔████╔██║██████╔╝██║
"               ╚██╗ ██╔╝██║██║╚██╔╝██║██╔══██╗██║
"                ╚████╔╝ ██║██║ ╚═╝ ██║██║  ██║╚██████╗
"                 ╚═══╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝ ╚═════╝
"
"""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""

" ============================================================
" GENERAL
" ============================================================

set nocompatible
filetype on
filetype plugin on
filetype indent on
syntax on

set number
set cursorline
set cursorcolumn
set shiftwidth=4
set tabstop=4
set expandtab
set nobackup
set scrolloff=10
set nowrap
set incsearch
set ignorecase
set smartcase
set showcmd
set showmode
set showmatch
set hlsearch
set history=1000
set wildmenu
set wildmode=list:longest
set wildignore=*.docx,*.jpg,*.png,*.gif,*.pdf,*.pyc,*.exe,*.flv,*.img,*.xlsx

" ============================================================
" PLUGINS
" ============================================================

call plug#begin('~/.vim/plugged')

  " Linting
  Plug 'dense-analysis/ale'

  " Git
  Plug 'tpope/vim-fugitive'

  " Commenting — gcc to toggle a line, gc in visual mode
  Plug 'tpope/vim-commentary'

  " Fuzzy file finding
  Plug 'junegunn/fzf', { 'do': { -> fzf#install() } }
  Plug 'junegunn/fzf.vim'

  " Autocomplete + LSP
  Plug 'neoclide/coc.nvim', {'branch': 'release'}

call plug#end()

" ============================================================
" ALE — linting with ruff + mypy
" ============================================================

let g:ale_linters = {
\   'python': ['ruff', 'mypy'],
\}

let g:ale_fixers = {
\   'python': ['ruff'],
\}

let g:ale_fix_on_save = 1
let g:ale_echo_msg_format = '[%linter%] %s [%severity%]'

" ============================================================
" COC — autocomplete
" ============================================================
" Run :CocInstall coc-pyright after first launch

" Use TAB to trigger and navigate autocomplete
inoremap <silent><expr> <TAB>
      \ coc#pum#visible() ? coc#pum#next(1) :
      \ CheckBackspace() ? "\<Tab>" :
      \ coc#refresh()
inoremap <expr><S-TAB> coc#pum#visible() ? coc#pum#prev(1) : "\<C-h>"

function! CheckBackspace() abort
  let col = col('.') - 1
  return !col || getline('.')[col - 1]  =~# '\s'
endfunction

" ENTER to confirm autocomplete selection
inoremap <silent><expr> <CR> coc#pum#visible() ? coc#pum#confirm() : "\<CR>"

" Go to definition
nmap <silent> gd <Plug>(coc-definition)

" Show documentation on K
nnoremap <silent> K :call ShowDocumentation()<CR>
function! ShowDocumentation()
  if CocAction('hasProvider', 'hover')
    call CocActionAsync('hover')
  else
    call feedkeys('K', 'in')
  endif
endfunction

" ============================================================
" FZF — fuzzy finding
" ============================================================

" \f to fuzzy find files
nnoremap <leader>f :Files<CR>

" \g to fuzzy grep across project
nnoremap <leader>g :Rg<CR>

" \b to switch between open buffers
nnoremap <leader>b :Buffers<CR>

" ============================================================
" MAPPINGS
" ============================================================

let mapleader = '\'

" Jump back to last cursor position
nnoremap <leader>\ ``

" Space to enter command mode
nnoremap <space> :

" jj to exit insert mode
inoremap jj <Esc>

" Open new line without staying in insert mode
nnoremap o o<esc>
nnoremap O O<esc>

" Keep search results centered
nnoremap n nzz
nnoremap N Nzz

" Yank to end of line
nnoremap Y y$

" Run current Python file with F5
nnoremap <f5> :w <CR>:!clear <CR>:!python3 % <CR>

" Open terminal split below with \t
nnoremap <leader>t :below terminal<CR>

" Split navigation
nnoremap <c-j> <c-w>j
nnoremap <c-k> <c-w>k
nnoremap <c-h> <c-w>h
nnoremap <c-l> <c-w>l

" Resize splits with arrow keys
noremap <c-up> <c-w>+
noremap <c-down> <c-w>-
noremap <c-left> <c-w>>
noremap <c-right> <c-w><

" ============================================================
" VIMSCRIPT
" ============================================================

augroup filetype_vim
    autocmd!
    autocmd FileType vim setlocal foldmethod=marker
augroup END

autocmd Filetype html setlocal tabstop=2 shiftwidth=2 expandtab

if version >= 703
    set undodir=~/.vim/backup
    set undofile
    set undoreload=10000
endif

augroup cursor_off
    autocmd!
    autocmd WinLeave * set nocursorline nocursorcolumn
    autocmd WinEnter * set cursorline cursorcolumn
augroup END

" ============================================================
" STATUS LINE
" ============================================================

set statusline=
set statusline+=\ %F\ %M\ %Y\ %R
set statusline+=%=
set laststatus=2
