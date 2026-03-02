import 'package:cloud_firestore/cloud_firestore.dart';

enum MessageType { text, image, file }

enum MessageStatus { sent, delivered, read }

class MessageModel {
  final String messageId;
  final String chatId;
  final String senderId;
  final String receiverId;
  final DateTime timestamp;
  final MessageType type;
  final String content;
  final MessageStatus status;
  final bool isDeleted;

  MessageModel({
    required this.messageId,
    required this.chatId,
    required this.senderId,
    required this.receiverId,
    required this.timestamp,
    required this.type,
    required this.content,
    this.status = MessageStatus.sent,
    this.isDeleted = false,
  });

  Map<String, dynamic> toMap() => {
        'messageId': messageId,
        'chatId': chatId,
        'senderId': senderId,
        'receiverId': receiverId,
        'timestamp': Timestamp.fromDate(timestamp),
        'type': type.toString().split('.').last,
        'content': content,
        'status': status.toString().split('.').last,
        'isDeleted': isDeleted,
      };

  factory MessageModel.fromMap(Map<String, dynamic> map) {
    return MessageModel(
      messageId: map['messageId'] as String,
      chatId: map['chatId'] as String,
      senderId: map['senderId'] as String,
      receiverId: map['receiverId'] as String,
      timestamp: (map['timestamp'] as Timestamp).toDate(),
      type: MessageType.values.firstWhere((e) =>
          e.toString().split('.').last == (map['type'] as String)),
      content: map['content'] as String,
      status: MessageStatus.values.firstWhere((e) =>
          e.toString().split('.').last == (map['status'] as String)),
      isDeleted: map['isDeleted'] as bool? ?? false,
    );
  }
}
