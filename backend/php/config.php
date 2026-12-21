<?php
// FastAPI adresi (aynı sunucuda çalışıyorsa 127.0.0.1 kalsın)
const FASTAPI_URL = 'http://127.0.0.1:8000/api';

// Tarayıcıdan geçmesine izin verilen yollar
const ALLOWED_PREFIXES = ['/bootstrap', '/sikayetler', '/rotalar'];
