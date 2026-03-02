import 'package:cloud_firestore/cloud_firestore.dart';

class PresenceService {
  final FirebaseFirestore _db = FirebaseFirestore.instance;

  /// Update user presence
  Future<void> updatePresence({
    required String userId,
    required bool isOnline,
  }) async {
    await _db.collection('users').doc(userId).update({
      'isOnline': isOnline,
      'lastSeen': FieldValue.serverTimestamp(),
    });
  }

  /// Set typing indicator
  Future<void> setTypingIndicator({
    required String chatId,
    required String userId,
    required bool isTyping,
  }) async {
    if (isTyping) {
      await _db
          .collection('chats')
          .doc(chatId)
          .collection('typing')
          .doc(userId)
          .set({
        'typingAt': FieldValue.serverTimestamp(),
      });
    } else {
      await _db
          .collection('chats')
          .doc(chatId)
          .collection('typing')
          .doc(userId)
          .delete();
    }
  }

  /// Listen to typing indicators
  Stream<List<String>> getTypingUsers(String chatId) {
    return _db
        .collection('chats')
        .doc(chatId)
        .collection('typing')
        .snapshots()
        .map((snapshot) {
      return snapshot.docs.map((doc) => doc.id).toList();
    });
  }

  /// Get user presence
  Stream<Map<String, dynamic>> getUserPresence(String userId) {
    return _db.collection('users').doc(userId).snapshots().map((doc) {
      return {
        'isOnline': doc['isOnline'] ?? false,
        'lastSeen': doc['lastSeen'],
      };
    });
  }
}
