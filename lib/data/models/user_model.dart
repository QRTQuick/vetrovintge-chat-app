class UserModel {
  final String uid;
  final String phone;
  final String name;
  final String photoUrl;
  final String status;

  UserModel({
    required this.uid,
    required this.phone,
    required this.name,
    required this.photoUrl,
    this.status = '',
  });

  Map<String, dynamic> toMap() => {
        'uid': uid,
        'phone': phone,
        'name': name,
        'photoUrl': photoUrl,
        'status': status,
      };

  factory UserModel.fromMap(Map<String, dynamic> map) => UserModel(
        uid: map['uid'] as String,
        phone: map['phone'] as String,
        name: map['name'] as String,
        photoUrl: map['photoUrl'] as String,
        status: map['status'] as String? ?? '',
      );
}
