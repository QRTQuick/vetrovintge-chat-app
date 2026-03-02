# VetroVintge Chat - Implementation Guide

## Implementation Patterns & Best Practices

This guide explains how to extend the application with additional features following the established patterns.

---

## 1. Adding a New Feature

### Example: Contacts Screen

#### Step 1: Create Feature Directory

```
lib/features/contacts/
├── data/
│   └── repositories/
│       └── contact_repository.dart
├── presentation/
│   ├── screens/
│   │   └── contacts_screen.dart
│   └── widgets/
│       └── contact_card.dart
```

#### Step 2: Create Data Layer

**contact_repository.dart:**
```dart
import 'package:cloud_firestore/cloud_firestore.dart';

class ContactRepository {
  final FirebaseFirestore _db = FirebaseFirestore.instance;

  Future<List<UserModel>> getContacts(String userId) async {
    final snapshot = await _db
        .collection('users')
        .doc(userId)
        .collection('contacts')
        .get();

    return snapshot.docs
        .map((doc) => UserModel.fromMap(doc.data()))
        .toList();
  }

  Future<void> addContact(String userId, String contactId) async {
    await _db
        .collection('users')
        .doc(userId)
        .collection('contacts')
        .doc(contactId)
        .set({'addedAt': FieldValue.serverTimestamp()});
  }
}
```

#### Step 3: Create Riverpod Provider

**In presentation/providers/contacts_provider.dart:**
```dart
final contactRepositoryProvider = Provider((ref) => ContactRepository());

final contactsProvider = 
    FutureProvider.family<List<UserModel>, String>((ref, userId) async {
  final repository = ref.watch(contactRepositoryProvider);
  return repository.getContacts(userId);
});
```

#### Step 4: Create UI Components

**contact_card.dart:**
```dart
class ContactCard extends StatelessWidget {
  final UserModel contact;
  final Function() onTap;

  const ContactCard({
    required this.contact,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return ListTile(
      leading: CircleAvatar(
        child: Text(contact.name.substring(0, 1)),
      ),
      title: Text(contact.name),
      subtitle: Text(contact.phone),
      onTap: onTap,
    );
  }
}
```

**contacts_screen.dart:**
```dart
class ContactsScreen extends ConsumerWidget {
  const ContactsScreen({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(authStateProvider).valueOrNull;
    
    if (user == null) return const SizedBox.shrink();

    final contactsAsync = ref.watch(contactsProvider(user.uid));

    return Scaffold(
      appBar: AppBar(title: const Text('Contacts')),
      body: contactsAsync.when(
        data: (contacts) => ListView.builder(
          itemCount: contacts.length,
          itemBuilder: (context, index) {
            return ContactCard(
              contact: contacts[index],
              onTap: () {
                // Navigate to chat
              },
            );
          },
        ),
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (error, st) => Center(child: Text('Error: $error')),
      ),
    );
  }
}
```

---

## 2. Riverpod Provider Patterns

### AsyncValue Handling

```dart
final someDataProvider = FutureProvider<SomeType>((ref) async {
  // Use .when() for type-safe handling
  final data = await ref.watch(someDataProvider);
  
  return data.when(
    data: (value) {
      // Success - value is non-null
      return value;
    },
    loading: () {
      // Loading state
      return SizedBox.shrink();
    },
    error: (error, stackTrace) {
      // Error state
      return Text('Error: $error');
    },
  );
});
```

### StateNotifier for Complex State

```dart
class ChatStateNotifier extends StateNotifier<ChatState> {
  ChatStateNotifier(this._chatService) 
    : super(const ChatState.initial());

  final ChatService _chatService;

  Future<void> loadMessages(String chatId) async {
    state = state.copyWith(isLoading: true);
    try {
      final messages = await _chatService.loadMessages(chatId);
      state = state.copyWith(
        messages: messages,
        isLoading: false,
      );
    } catch (e) {
      state = state.copyWith(
        error: e.toString(),
        isLoading: false,
      );
    }
  }
}
```

### Family Providers for Parameters

```dart
// Pass parameter to provider
final userDetailsProvider = 
  FutureProvider.family<UserModel, String>((ref, userId) async {
    final userService = ref.watch(userServiceProvider);
    return userService.getUserById(userId);
  });

// Use in widget
final user = ref.watch(userDetailsProvider(userId));
```

---

## 3. Firebase Best Practices

### Firestore Query Optimization

```dart
// ❌ BAD: Full collection scan
final docs = await _db.collection('users').get();

// ✅ GOOD: Indexed query with limit
final docs = await _db
    .collection('users')
    .where('isOnline', isEqualTo: true)
    .limit(20)
    .get();
```

### Atomic Updates

```dart
// ✅ Use transaction for multi-document updates
await _db.runTransaction((transaction) async {
  final messageRef = _db
      .collection('chats').doc(chatId).collection('messages').doc(messageId);
  
  final chatRef = _db.collection('chats').doc(chatId);
  
  transaction.update(messageRef, {'status': 'delivered'});
  transaction.update(chatRef, {'lastMessageTime': FieldValue.serverTimestamp()});
});
```

### Stream Subscription Management

```dart
// ❌ AVOID: Keep stream alive unnecessarily
Stream<List<Message>> getMessages(String chatId) {
  return _db.collection('messages').snapshots().map(...);
}

// ✅ GOOD: Clean up subscriptions in provider
final messagesProvider = 
  StreamProvider.family<List<MessageModel>, String>((ref, chatId) {
    return ChatService().getMessages(chatId);
    // Auto-cleanup when ref is disposed
  });
```

---

## 4. Error Handling

### Service Layer Error Handling

```dart
class ChatService {
  Future<void> sendMessage({...}) async {
    try {
      // Validation
      if (content.isEmpty) {
        throw ValidationException('Message cannot be empty');
      }

      // Operation
      await _db.collection('messages').add({...});
    } on FirebaseException catch (e) {
      throw ChatException('Failed to send message: ${e.message}');
    } catch (e) {
      throw ChatException('Unexpected error: $e');
    }
  }
}

class ChatException implements Exception {
  final String message;
  ChatException(this.message);

  @override
  String toString() => message;
}
```

### UI Layer Error Handling

```dart
Widget build(BuildContext context, WidgetRef ref) {
  final messagesAsync = ref.watch(messagesProvider(chatId));

  return messagesAsync.when(
    data: (messages) => MessageList(messages: messages),
    loading: () => const MessageSkeleton(),
    error: (error, st) {
      return ErrorWidget(
        message: error.toString(),
        onRetry: () => ref.refresh(messagesProvider(chatId)),
      );
    },
  );
}
```

---

## 5. Local Caching with Hive (Optional)

### Setup Hive

```dart
// In main.dart
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  
  // Initialize Hive
  await Hive.initFlutter();
  Hive.registerAdapter(MessageModelAdapter());
  
  await Firebase.initializeApp(...);
  
  runApp(const ProviderScope(child: MyApp()));
}
```

### Create Hive Box Adapter

```dart
@HiveType(typeId: 0)
class MessageModel {
  @HiveField(0)
  final String messageId;
  
  @HiveField(1)
  final String content;
  
  // ... other fields
}
```

### Cache Management

```dart
class CacheService {
  Future<void> saveMessages(String chatId, List<MessageModel> messages) async {
    final box = Hive.box<MessageModel>('messages_$chatId');
    await box.clear();
    await box.addAll(messages);
  }

  Future<List<MessageModel>> getCachedMessages(String chatId) async {
    final box = Hive.box<MessageModel>('messages_$chatId');
    return box.values.toList();
  }
}
```

---

## 6. Security Best Practices

### Validate User Input

```dart
// Validate before sending to Firestore
class InputValidator {
  static bool isValidPhone(String phone) {
    return RegExp(r'^\+?1?\d{9,15}$')
        .hasMatch(phone.replaceAll(RegExp(r'[^\d]'), ''));
  }

  static bool isValidMessage(String message) {
    return message.trim().isNotEmpty && message.length <= 1000;
  }
}
```

### Secure Local Storage

```dart
// Don't store sensitive data in plain text
// ✅ Use flutter_secure_storage for tokens
final storage = FlutterSecureStorage();

await storage.write(key: 'fcm_token', value: token);
final retrievedToken = await storage.read(key: 'fcm_token');
```

---

## 7. Testing

### Unit Tests

```dart
void main() {
  group('ChatService', () {
    late ChatService chatService;
    late MockFirebaseFirestore mockDb;

    setUp(() {
      mockDb = MockFirebaseFirestore();
      chatService = ChatService(db: mockDb);
    });

    test('sendMessage adds document to Firestore', () async {
      await chatService.sendMessage(
        chatId: 'chat1',
        content: 'Hello',
        type: MessageType.text,
      );

      verify(mockDb.collection('messages').add(any)).called(1);
    });
  });
}
```

### Widget Tests

```dart
void main() {
  group('ChatBubble', () {
    testWidgets('displays message content', (WidgetTester tester) async {
      final message = MessageModel(
        messageId: '1',
        content: 'Hello',
        // ... other fields
      );

      await tester.pumpWidget(
        MaterialApp(
          home: ChatBubble(
            message: message,
            isCurrentUser: true,
          ),
        ),
      );

      expect(find.text('Hello'), findsOneWidget);
    });
  });
}
```

---

## 8. Performance Tips

### Message Pagination

```dart
class ChatScreen extends ConsumerWidget {
  final ScrollController _scrollController = ScrollController();

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    _scrollController.addListener(() {
      // Load more messages when scrolling to top
      if (_scrollController.position.pixels > 500) {
        ref.refresh(messagesProvider(chatId));
      }
    });
  }
}
```

### Debounce Typing Indicator

```dart
class MessageInput extends StatefulWidget {
  @override
  _MessageInputState createState() => _MessageInputState();
}

class _MessageInputState extends State<MessageInput> {
  Timer? _typingTimer;

  void _onTyping(String value) {
    _typingTimer?.cancel();
    
    // Debounce typing indicator
    _typingTimer = Timer(const Duration(milliseconds: 500), () {
      ref.read(presenceServiceProvider).setTypingIndicator(
        chatId: chatId,
        userId: userId,
        isTyping: false,
      );
    });
  }
}
```

---

## 9. Deployment Checklist

- [ ] Update `pubspec.yaml` version
- [ ] Update app icons in `android/app/src/main/res/`
- [ ] Configure signing keys for Android
- [ ] Test on physical devices
- [ ] Review Firestore rules
- [ ] Set up Firebase Cloud Functions
- [ ] Configure GitHub Actions secrets
- [ ] Create release on GitHub
- [ ] Upload to app stores

---

## 10. Common Patterns

### Observer Pattern for Presence

```dart
class AppLifecycleObserver extends WidgetsBindingObserver {
  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    final presenceService = PresenceService();
    
    if (state == AppLifecycleState.resumed) {
      presenceService.updatePresence(userId: userId, isOnline: true);
    } else if (state == AppLifecycleState.paused) {
      presenceService.updatePresence(userId: userId, isOnline: false);
    }
  }
}
```

### Builder Pattern for Complex Objects

```dart
class MessageBuilder {
  String? _content;
  MessageType? _type;
  
  MessageBuilder withContent(String content) {
    _content = content;
    return this;
  }
  
  MessageBuilder withType(MessageType type) {
    _type = type;
    return this;
  }
  
  MessageModel build({
    required String chatId,
    required String senderId,
    required String receiverId,
  }) {
    return MessageModel(
      messageId: const Uuid().v4(),
      chatId: chatId,
      senderId: senderId,
      receiverId: receiverId,
      content: _content ?? '',
      type: _type ?? MessageType.text,
      timestamp: DateTime.now(),
    );
  }
}
```

---

## Additional Resources

- [Flutter Best Practices](https://flutter.dev/docs/testing/best-practices)
- [Firebase Firestore Best Practices](https://firebase.google.com/docs/firestore/best-practices)
- [Riverpod Documentation](https://riverpod.dev)
- [Clean Architecture Guide](https://resocoder.com/flutter-clean-architecture)

---

**Document Version**: 1.0
**Last Updated**: March 2, 2026
