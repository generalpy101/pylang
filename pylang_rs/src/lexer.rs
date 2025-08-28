enum TokenType {
    LEFT_PAREN,
    RIGHT_PAREN,
    LEFT_BRACE,
    RIGHT_BRACE,
    LEFT_BRACKET,
    RIGHT_BRACKET,
    COMMA,
    DOT,
    MINUS,
    PLUS,
    SEMICOLON,
    COLON,
    SLASH,
    STAR,

    //  One or two character tokens
    BANG,
    BANG_EQUAL,
    EQUAL,
    EQUAL_EQUAL,
    GREATER,
    GREATER_EQUAL,
    LESS,
    LESS_EQUAL,

    //  Literals
    IDENTIFIER,
    STRING,
    NUMBER,

    // Keywords
    AND,
    CLASS,
    CONTINUE,
    ELSE,
    FALSE,
    DEF,
    FOR,
    IF,
    NIL,
    OR,
    PRINT,
    RETURN,
    SUPER,
    SELF,
    TRUE,
    VAR,
    WHILE,
    BREAK,

    EOF,
}

struct Token {
    token_type: TokenType,
    lexeme: String,
    literal: Option<String>,
    line: usize,
}

const WHITESPACES_TO_IGNORE: [char; 3] = [' ', '\r', '\t'];
const NEWLINE: char = '\n';
const STRING_DELIMITER: char = '"';
const VALID_IDENTIFIER_CHARACTERS: [char; 53] = [
    'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p',
    'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z',
    '_',
    // Uppercase letters
    'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J',
    'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T',
    'U', 'V', 'W', 'X', 'Y', 'Z',
    // // Digits
    // '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',
];

const KEYWORDS_TOKEN_MAP: [(TokenType, &str); 18] = [
    (TokenType::AND, "and"),
    (TokenType::CLASS, "class"),
    (TokenType::CONTINUE, "continue"),
    (TokenType::ELSE, "else"),
    (TokenType::FALSE, "false"),
    (TokenType::DEF, "def"),
    (TokenType::FOR, "for"),
    (TokenType::IF, "if"),
    (TokenType::NIL, "nil"),
    (TokenType::OR, "or"),
    (TokenType::PRINT, "print"),
    (TokenType::RETURN, "return"),
    (TokenType::SUPER, "super"),
    (TokenType::SELF, "self"),
    (TokenType::TRUE, "true"),
    (TokenType::VAR, "var"),
    (TokenType::WHILE, "while"),
    (TokenType::BREAK, "break"),
];

impl Token {
    fn new(token_type: TokenType, lexeme: String, literal: Option<String>, line: usize) -> Self {
        Token {
            token_type,
            lexeme,
            literal,
            line,
        }
    }
}

impl TokenType {
    fn from_str(s: &str) -> Option<TokenType> {
        KEYWORDS_TOKEN_MAP.iter().find_map(|&(token_type, keyword)| {
            if s == keyword {
                Some(token_type)
            } else {
                None
            }
        })
    }
}