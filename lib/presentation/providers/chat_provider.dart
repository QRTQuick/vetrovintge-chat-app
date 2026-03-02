import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/services/chat_service.dart';
import '../../../core/services/presence_service.dart';
import '../../../data/models/message_model.dart';
import 'package:cloud_firestore/cloud_firestore.dart';

final chatServiceProvider = Provider((ref) => ChatService());
final presenceServiceProvider = Provider((ref) => PresenceService());

// Get messages for a specific chat
final messagesProvider =
    StreamProvider.family<List<MessageModel>, String>((ref, chatId) {
  final chatService = ref.watch(chatServiceProvider);
  return chatService.getMessages(chatId);
});

// Typing indicator stream
final typingIndicatorProvider =
    StreamProvider.family<List<String>, String>((ref, chatId) {
  final presenceService = ref.watch(presenceServiceProvider);
  return presenceService.getTypingUsers(chatId);
});

// State for handling message sending
class MessageSendingState {
  final bool isLoading;
  final String? error;

  MessageSendingState({
    this.isLoading = false,
    this.error,
  });

  MessageSendingState copyWith({
    bool? isLoading,
    String? error,
  }) =>
      MessageSendingState(
        isLoading: isLoading ?? this.isLoading,
        error: error ?? this.error,
      );
}

class MessageNotifier extends StateNotifier<MessageSendingState> {
  final ChatService _chatService;
  final PresenceService _presenceService;

  MessageNotifier(this._chatService, this._presenceService)
      : super(MessageSendingState());

  Future<bool> sendMessage({
    required String chatId,
    required String senderId,
    required String receiverId,
    required String content,
    required MessageType type,
  }) async {
    state = state.copyWith(isLoading: true, error: null);
    try {
      await _chatService.sendMessage(
        chatId: chatId,
        senderId: senderId,
        receiverId: receiverId,
        content: content,
        type: type,
      );
      state = state.copyWith(isLoading: false);
      return true;
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        error: e.toString(),
      );
      return false;
    }
  }

  Future<void> setTypingIndicator({
    required String chatId,
    required String userId,
    required bool isTyping,
  }) async {
    try {
      await _presenceService.setTypingIndicator(
        chatId: chatId,
        userId: userId,
        isTyping: isTyping,
      );
    } catch (e) {
      state = state.copyWith(error: e.toString());
    }
  }

  Future<bool> deleteMessage(String chatId, String messageId) async {
    try {
      await _chatService.deleteMessage(chatId, messageId);
      return true;
    } catch (e) {
      state = state.copyWith(error: e.toString());
      return false;
    }
  }
}

final messageProvider =
    StateNotifierProvider<MessageNotifier, MessageSendingState>((ref) {
  final chatService = ref.watch(chatServiceProvider);
  final presenceService = ref.watch(presenceServiceProvider);
  return MessageNotifier(chatService, presenceService);
});
