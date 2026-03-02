// Encryption utility for optional message encryption

import 'package:encrypt/encrypt.dart' as encrypt;

class EncryptionService {
  // Generate a key for encryption
  static encrypt.Key generateKey() {
    return encrypt.Key.fromSecureRandom(32);
  }

  // Generate IV for cipher block chaining
  static encrypt.IV generateIV() {
    return encrypt.IV.fromSecureRandom(16);
  }

  // Encrypt message
  static String encryptMessage(String plainText, encrypt.Key key) {
    final iv = generateIV();
    final encrypter = encrypt.Encrypter(encrypt.AES(key));
    final encrypted = encrypter.encrypt(plainText, iv: iv);
    
    // Return IV + encrypted data encoded in base64
    return '${iv.base64}:${encrypted.base64}';
  }

  // Decrypt message
  static String decryptMessage(String encryptedText, encrypt.Key key) {
    try {
      final parts = encryptedText.split(':');
      final iv = encrypt.IV.fromBase64(parts[0]);
      final encrypted = encrypt.Encrypted.fromBase64(parts[1]);
      
      final encrypter = encrypt.Encrypter(encrypt.AES(key));
      final decrypted = encrypter.decrypt(encrypted, iv: iv);
      
      return decrypted;
    } catch (e) {
      throw Exception('Decryption failed: $e');
    }
  }

  // Hash function for key derivation
  static String hashKey(String input) {
    // In production, use a proper key derivation function
    return input;
  }
}
