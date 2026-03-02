import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_storage/firebase_storage.dart';
import '../../data/models/message_model.dart';
import 'package:uuid/uuid.dart';
import 'dart:io';

class ChatService {
  final FirebaseFirestore _db = FirebaseFirestore.instance;
  final FirebaseStorage _storage = FirebaseStorage.instance;

  /// Send a message
  Future<String> sendMessage({
    required String chatId,
    required String senderId,
    required String receiverId,
    required String content,
    required MessageType type,
  }) async {
    final messageId = const Uuid().v4();
    final now = DateTime.now();

    await _db
        .collection('chats')
        .doc(chatId)
        .collection('messages')
        .doc(messageId)
        .set({
      'messageId': messageId,
      'chatId': chatId,
      'senderId': senderId,
      'receiverId': receiverId,
      'timestamp': Timestamp.fromDate(now),
      'type': type.toString().split('.').last,
      'content': content,
      'status': 'sent',
      'isDeleted': false,
    });

    // Update chat document with last message
    await _db.collection('chats').doc(chatId).update({
      'lastMessage': content,
      'lastMessageTime': Timestamp.fromDate(now),
      'lastSenderId': senderId,
    });

    return messageId;
  }

  /// Get messages for a chat (paginated)
  Stream<List<MessageModel>> getMessages(
    String chatId, {
    int limit = 20,
    DocumentSnapshot? startAfter,
  }) {
    Query query = _db
        .collection('chats')
        .doc(chatId)
        .collection('messages')
        .orderBy('timestamp', descending: true)
        .limit(limit);

    if (startAfter != null) {
      query = query.startAfterDocument(startAfter);
    }

    return query.snapshots().map((snapshot) {
      return snapshot.docs
          .map((doc) => MessageModel.fromMap(doc.data() as Map<String, dynamic>))
          .toList();
    });
  }

  /// Update message status
  Future<void> updateMessageStatus(
    String chatId,
    String messageId,
    MessageStatus status,
  ) async {
    await _db
        .collection('chats')
        .doc(chatId)
        .collection('messages')
        .doc(messageId)
        .update({
      'status': status.toString().split('.').last,
    });
  }

  /// Create or get chat document
  Future<String> createOrGetChat({
    required String userId1,
    required String userId2,
  }) async {
    final sortedIds = [userId1, userId2]..sort();
    final chatId = '${sortedIds[0]}_${sortedIds[1]}';

    await _db.collection('chats').doc(chatId).set({
      'participants': [userId1, userId2],
      'createdAt': FieldValue.serverTimestamp(),
      'lastMessageTime': null,
      'lastMessage': null,
    }, SetOptions(merge: true));

    return chatId;
  }

  /// Upload file/image
  Future<String> uploadFile(
    String filePath,
    String chatId,
    String fileName,
  ) async {
    final ref = _storage.ref().child('chats/$chatId/$fileName');
    final uploadTask = ref.putFile(File(filePath));
    final snapshot = await uploadTask;
    return await snapshot.ref.getDownloadURL();
  }

  /// Delete message
  Future<void> deleteMessage(String chatId, String messageId) async {
    await _db
        .collection('chats')
        .doc(chatId)
        .collection('messages')
        .doc(messageId)
        .update({'isDeleted': true});
  }
}
